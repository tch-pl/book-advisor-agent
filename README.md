# 📚 Book Advisor Agent

An AI-powered book recommendation agent that learns your preferences and maintains your reading history.

## Features

✨ **Smart Recommendations** - Get personalized book suggestions based on your preferences  
💾 **Persistent Memory** - Remembers books you've read and past recommendations  
🔍 **Book Search** - Searches Open Library's vast database  
📊 **Reading Stats** - Track your reading journey  
🚫 **No Duplicates** - Never recommends books you've already read  

## Installation

```bash
# Install dependencies
pip install requests

# Or using py
py -m pip install requests
```

## Quick Start

```bash
# Run the interactive agent
python book_advisor.py
```

## Usage Examples

### Interactive Mode

```
📚 Book Advisor Agent
==================================================
I can help you find your next great read!

Commands:
  - 'recommend' or 'suggest': Get book recommendations
  - 'read <title> by <author>': Mark a book as read
  - 'stats': View your reading statistics
  - 'history': View books you've read
  - 'quit': Exit
==================================================

💬 You: I want a sci-fi thriller

🔍 Searching for: I want a sci-fi thriller

📚 Here are my top recommendations:

1. Project Hail Mary
   by Andy Weir
   Published: 2021
   Genres: Science Fiction, Thriller, Space

2. The Three-Body Problem
   by Liu Cixin
   Published: 2008
   Genres: Science Fiction, Hard Science Fiction
```

### Programmatic Usage

```python
from book_advisor import BookAdvisorAgent

# Create agent
agent = BookAdvisorAgent()

# Mark books as read
agent.mark_book_as_read("1984", "George Orwell", rating=5)
agent.mark_book_as_read("Dune", "Frank Herbert", rating=4)

# Update preferences
agent.update_preferences(
    favorite_genres=["Science Fiction", "Fantasy"],
    favorite_authors=["Isaac Asimov", "Ursula K. Le Guin"]
)

# Get recommendations
result = agent.get_recommendation("I want epic fantasy with magic systems")

for book in result['recommendations']:
    print(f"{book['title']} by {book['author']}")
```

## Storage

The agent stores data in the `book_advisor_data/` directory:

- **`books_read.json`** - Your reading history with ratings and notes
- **`recommendations_history.json`** - Past recommendations for learning
- **`user_preferences.json`** - Your favorite genres, authors, etc.

## Architecture

```
BookAdvisorAgent
├── BookStorage (Persistent memory)
│   ├── Load/Save books read
│   ├── Load/Save recommendations
│   └── Load/Save preferences
├── BookSearchTool (External API)
│   ├── Search by title/author
│   └── Search by genre/subject
└── Agent Logic
    ├── Filter already-read books
    ├── Apply user preferences
    └── Generate reasoning
```

## API Used

- **Open Library API** - Free, no API key required
  - Search endpoint: `https://openlibrary.org/search.json`
  - Documentation: https://openlibrary.org/dev/docs/api/search

## Future Enhancements

- [ ] Integration with Goodreads API
- [ ] Book ratings from multiple sources
- [ ] Reading goals and challenges
- [ ] Export reading list to CSV
- [ ] GUI interface
- [ ] Multi-user support
- [ ] Book club features

## License

MIT License - Feel free to use and modify!
