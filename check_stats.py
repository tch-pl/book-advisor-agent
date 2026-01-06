"""
Check the reading stats
"""

from book_advisor import BookAdvisorAgent

# Create agent
agent = BookAdvisorAgent()

# Get stats
stats = agent.get_reading_stats()

print("Reading Stats:")
print(f"  Total books read: {stats['total_books_read']}")
print(f"  Recommendations given: {stats['total_recommendations_given']}")
print(f"  Average rating: {stats['average_rating']}/5")
print(f"  Most common subjects: {stats['most_common_subjects']}")

print("\n" + "="*50)
print("Books in library:")
books = agent.get_books_read()
for i, book in enumerate(books, 1):
    rating = f" (rated {book['rating']}/5)" if book.get('rating') else ""
    notes = f" - {book.get('notes', '')}" if book.get('notes') else ""
    print(f"{i}. {book['title']} by {book['author']}{rating}{notes}")
