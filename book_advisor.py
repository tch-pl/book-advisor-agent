"""
Book Advisor Agent
An AI agent that recommends books based on user preferences and maintains reading history.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
import requests


class BookStorage:
    """Handles persistent storage for the book advisor agent."""
    
    def __init__(self, storage_dir="book_advisor_data"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        
        self.books_read_file = os.path.join(storage_dir, "books_read.json")
        self.recommendations_file = os.path.join(storage_dir, "recommendations_history.json")
        self.preferences_file = os.path.join(storage_dir, "user_preferences.json")
    
    def load_books_read(self) -> List[Dict]:
        """Load list of books the user has read."""
        if os.path.exists(self.books_read_file):
            with open(self.books_read_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_book_read(self, book: Dict):
        """Add a book to the read list."""
        books = self.load_books_read()
        
        # Check if already exists
        if not any(b.get('title') == book.get('title') and 
                   b.get('author') == book.get('author') for b in books):
            book['date_added'] = datetime.now().isoformat()
            books.append(book)
            
            with open(self.books_read_file, 'w', encoding='utf-8') as f:
                json.dump(books, f, indent=2, ensure_ascii=False)
            return True
        return False
    
    def load_recommendations_history(self) -> List[Dict]:
        """Load history of past recommendations."""
        if os.path.exists(self.recommendations_file):
            with open(self.recommendations_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_recommendation(self, recommendation: Dict):
        """Save a recommendation to history."""
        history = self.load_recommendations_history()
        recommendation['date'] = datetime.now().isoformat()
        history.append(recommendation)
        
        with open(self.recommendations_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    
    def load_preferences(self) -> Dict:
        """Load user preferences."""
        if os.path.exists(self.preferences_file):
            with open(self.preferences_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "favorite_genres": [],
            "favorite_authors": [],
            "disliked_genres": [],
            "reading_goals": []
        }
    
    def update_preferences(self, preferences: Dict):
        """Update user preferences."""
        current = self.load_preferences()
        current.update(preferences)
        
        with open(self.preferences_file, 'w', encoding='utf-8') as f:
            json.dump(current, f, indent=2, ensure_ascii=False)


class BookSearchTool:
    """Tool to search for books using Open Library API."""
    
    @staticmethod
    def search_books(query: str, limit: int = 5) -> List[Dict]:
        """Search for books by title, author, or subject."""
        try:
            url = "https://openlibrary.org/search.json"
            params = {
                "q": query,
                "limit": limit,
                "fields": "title,author_name,first_publish_year,subject,isbn,cover_i"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            books = []
            for doc in data.get('docs', []):
                book = {
                    "title": doc.get('title', 'Unknown'),
                    "author": doc.get('author_name', ['Unknown'])[0] if doc.get('author_name') else 'Unknown',
                    "year": doc.get('first_publish_year'),
                    "subjects": doc.get('subject', [])[:5],  # First 5 subjects
                    "isbn": doc.get('isbn', [None])[0] if doc.get('isbn') else None,
                    "cover_id": doc.get('cover_i')
                }
                books.append(book)
            
            return books
        except Exception as e:
            print(f"Error searching books: {e}")
            return []
    
    @staticmethod
    def get_book_by_subject(subject: str, limit: int = 5) -> List[Dict]:
        """Get books by subject/genre."""
        return BookSearchTool.search_books(f"subject:{subject}", limit)


class BookAdvisorAgent:
    """
    AI-powered book advisor agent with memory.
    
    Features:
    - Asks clarifying questions to understand preferences
    - Searches for book recommendations
    - Remembers books you've read
    - Avoids recommending books you've already read
    - Learns from your preferences over time
    """
    
    def __init__(self, storage_dir="book_advisor_data"):
        self.storage = BookStorage(storage_dir)
        self.search_tool = BookSearchTool()
        self.conversation_context = []
    
    def mark_book_as_read(self, title: str, author: str, rating: Optional[int] = None, 
                          notes: Optional[str] = None) -> str:
        """Mark a book as read."""
        book = {
            "title": title,
            "author": author,
            "rating": rating,
            "notes": notes
        }
        
        if self.storage.save_book_read(book):
            return f"[OK] Added '{title}' by {author} to your reading list!"
        else:
            return f"'{title}' by {author} is already in your reading list."
    
    def get_books_read(self) -> List[Dict]:
        """Get all books the user has read."""
        return self.storage.load_books_read()
    
    def has_read_book(self, title: str, author: str) -> bool:
        """Check if user has already read a book."""
        books_read = self.get_books_read()
        title_lower = title.lower()
        author_lower = author.lower()
        
        return any(
            b.get('title', '').lower() == title_lower and 
            b.get('author', '').lower() == author_lower 
            for b in books_read
        )
    
    def get_recommendation(self, user_request: str, interactive: bool = True) -> Dict:
        """
        Get book recommendations based on user request.
        
        Args:
            user_request: User's request (e.g., "I want a sci-fi thriller")
            interactive: If True, may ask clarifying questions
        
        Returns:
            Dictionary with recommendations and reasoning
        """
        # Analyze request and preferences
        preferences = self.storage.load_preferences()
        books_read = self.get_books_read()
        
        # Extract keywords from request
        request_lower = user_request.lower()
        
        # Determine search strategy
        if any(word in request_lower for word in ['like', 'similar', 'same as']):
            # User wants books similar to something
            search_query = user_request
        elif any(genre in request_lower for genre in ['sci-fi', 'fantasy', 'mystery', 'thriller', 'romance']):
            # User specified a genre
            search_query = user_request
        else:
            # General request - use preferences
            if preferences.get('favorite_genres'):
                search_query = f"subject:{preferences['favorite_genres'][0]}"
            else:
                search_query = user_request
        
        # Search for books
        print(f"[Searching for: {search_query}]")
        candidates = self.search_tool.search_books(search_query, limit=10)
        
        # Filter out books already read
        recommendations = []
        for book in candidates:
            if not self.has_read_book(book['title'], book['author']):
                recommendations.append(book)
            
            if len(recommendations) >= 5:
                break
        
        # Save recommendation to history
        recommendation_record = {
            "request": user_request,
            "recommendations": recommendations,
            "context": {
                "books_read_count": len(books_read),
                "preferences": preferences
            }
        }
        self.storage.save_recommendation(recommendation_record)
        
        return {
            "recommendations": recommendations,
            "reasoning": self._generate_reasoning(user_request, recommendations, preferences)
        }
    
    def _generate_reasoning(self, request: str, recommendations: List[Dict], 
                           preferences: Dict) -> str:
        """Generate explanation for recommendations."""
        reasoning = f"Based on your request: '{request}'\n\n"
        
        if preferences.get('favorite_genres'):
            reasoning += f"Considering your favorite genres: {', '.join(preferences['favorite_genres'])}\n"
        
        books_read = self.get_books_read()
        if books_read:
            reasoning += f"Avoiding {len(books_read)} books you've already read.\n"
        
        return reasoning
    
    def update_preferences(self, **kwargs):
        """Update user preferences."""
        self.storage.update_preferences(kwargs)
    
    def get_reading_stats(self) -> Dict:
        """Get statistics about reading history."""
        books_read = self.get_books_read()
        recommendations = self.storage.load_recommendations_history()
        
        # Calculate stats
        total_books = len(books_read)
        rated_books = [b for b in books_read if b.get('rating')]
        avg_rating = sum(b['rating'] for b in rated_books) / len(rated_books) if rated_books else 0
        
        # Extract genres from read books
        all_subjects = []
        for book in books_read:
            if 'subjects' in book:
                all_subjects.extend(book['subjects'])
        
        return {
            "total_books_read": total_books,
            "total_recommendations_given": len(recommendations),
            "average_rating": round(avg_rating, 1),
            "most_common_subjects": list(set(all_subjects))[:5] if all_subjects else []
        }
    
    def parse_author_statement(self, user_input: str) -> Dict:
        """
        Parse statements like "I've read all Tom Clancy books" or "Tom Clancy's bibliography I know all".
        
        Returns dict with:
        - action: 'mark_read', 'add_preference', or None
        - author: author name
        - message: response to user
        """
        input_lower = user_input.lower()
        author_name = None
        
        # Pattern 1: "Author's bibliography I know all" or "Author's books I know"
        if "'s" in user_input and ("know" in input_lower or "read" in input_lower):
            try:
                # Extract author name before possessive
                possessive_idx = user_input.find("'s")
                author_name = user_input[:possessive_idx].strip()
            except:
                pass
        
        # Pattern 2: "I know all Author's bibliography" or "I've read all Author's books"
        if not author_name:
            patterns = [
                ("know all", "'s"),
                ("read all", "'s"),
                ("finished all", "'s"),
            ]
            
            for pattern1, pattern2 in patterns:
                if pattern1 in input_lower and pattern2 in user_input:
                    try:
                        start_idx = input_lower.find(pattern1) + len(pattern1)
                        end_idx = user_input.find(pattern2, start_idx)
                        author_name = user_input[start_idx:end_idx].strip()
                        break
                    except:
                        pass
        
        # If we found an author name, fetch and mark their books
        if author_name:
            try:
                # Fetch books by this author
                print(f"\n[Searching for books by {author_name}...]")
                books = self.search_tool.search_books(f"author:{author_name}", limit=20)
                
                if books:
                    # Mark all as read
                    count = 0
                    for book in books:
                        if self.storage.save_book_read({
                            "title": book['title'],
                            "author": book['author'],
                            "rating": None,
                            "notes": "Auto-added from author statement"
                        }):
                            count += 1
                    
                    # Update preferences
                    prefs = self.storage.load_preferences()
                    if author_name not in prefs.get('favorite_authors', []):
                        if 'favorite_authors' not in prefs:
                            prefs['favorite_authors'] = []
                        prefs['favorite_authors'].append(author_name)
                        self.storage.update_preferences(prefs)
                    
                    return {
                        'action': 'mark_read',
                        'author': author_name,
                        'count': count,
                        'message': f"[OK] Marked {count} books by {author_name} as read and added to your favorite authors!"
                    }
            except Exception as e:
                print(f"[DEBUG] Error processing author: {e}")
        
        # Check for preference statements ("I love Author" or "I like Author's books")
        preference_patterns = ["love", "like", "enjoy", "favorite", "fan of"]
        for pattern in preference_patterns:
            if pattern in input_lower:
                try:
                    start_idx = input_lower.find(pattern) + len(pattern)
                    author_segment = user_input[start_idx:].strip()
                    
                    # Clean up
                    author_name = author_segment.replace("'s books", "").replace("books", "").strip()
                    
                    if author_name:
                        prefs = self.storage.load_preferences()
                        if 'favorite_authors' not in prefs:
                            prefs['favorite_authors'] = []
                        
                        if author_name not in prefs['favorite_authors']:
                            prefs['favorite_authors'].append(author_name)
                            self.storage.update_preferences(prefs)
                            
                            return {
                                'action': 'add_preference',
                                'author': author_name,
                                'message': f"[OK] Added {author_name} to your favorite authors!"
                            }
                except Exception as e:
                    print(f"[DEBUG] Error parsing preference: {e}")
        
        return {'action': None}
    
    def interactive_session(self):
        """Run an interactive book advisor session."""
        print("Book Advisor Agent")
        print("=" * 50)
        print("I can help you find your next great read!")
        print("\nCommands:")
        print("  - 'recommend' or 'suggest': Get book recommendations")
        print("  - 'read <title> by <author>': Mark a book as read")
        print("  - \"I've read all <author>'s books\": Mark author's books as read")
        print("  - 'stats': View your reading statistics")
        print("  - 'history': View books you've read")
        print("  - 'quit': Exit")
        print("=" * 50)
        
        while True:
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("Happy reading!")
                break
            
            elif user_input.lower() == 'stats':
                stats = self.get_reading_stats()
                print(f"\nYour Reading Stats:")
                print(f"  Books read: {stats['total_books_read']}")
                print(f"  Recommendations given: {stats['total_recommendations_given']}")
                if stats['average_rating'] > 0:
                    print(f"  Average rating: {stats['average_rating']}/5")
            
            elif user_input.lower() == 'history':
                books = self.get_books_read()
                if books:
                    print(f"\nBooks you've read ({len(books)}):")
                    for book in books[-10:]:  # Last 10
                        rating = f" *{book['rating']}/5" if book.get('rating') else ""
                        print(f"  - {book['title']} by {book['author']}{rating}")
                else:
                    print("No books in your reading history yet.")
            
            elif user_input.lower().startswith('read '):
                # Parse "read <title> by <author>"
                try:
                    parts = user_input[5:].split(' by ')
                    if len(parts) == 2:
                        title, author = parts[0].strip(), parts[1].strip()
                        print(self.mark_book_as_read(title, author))
                    else:
                        print("[ERROR] Format: read <title> by <author>")
                except:
                    print("[ERROR] Format: read <title> by <author>")
            
            else:
                # First, check if this is an author statement
                author_result = self.parse_author_statement(user_input)
                
                if author_result.get('action'):
                    print(f"\n{author_result['message']}")
                    if author_result.get('count'):
                        print(f"Total books in your library: {len(self.get_books_read())}")
                else:
                    # Treat as recommendation request
                    print("\nLet me find some recommendations for you...")
                    result = self.get_recommendation(user_input)
                    
                    print(f"\n{result['reasoning']}")
                    print(f"\nHere are my top recommendations:\n")
                    
                    for i, book in enumerate(result['recommendations'], 1):
                        print(f"{i}. {book['title']}")
                        print(f"   by {book['author']}")
                        if book['year']:
                            print(f"   Published: {book['year']}")
                        if book['subjects']:
                            print(f"   Genres: {', '.join(book['subjects'][:3])}")
                        print()


# Example usage
if __name__ == "__main__":
    # Create agent
    agent = BookAdvisorAgent()
    
    # Example: Mark some books as read
    # agent.mark_book_as_read("1984", "George Orwell", rating=5)
    # agent.mark_book_as_read("Dune", "Frank Herbert", rating=4)
    
    # Example: Update preferences
    # agent.update_preferences(favorite_genres=["Science Fiction", "Fantasy"])
    
    # Start interactive session
    agent.interactive_session()
