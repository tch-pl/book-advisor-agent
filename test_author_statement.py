"""
Test the author statement parsing feature
"""

from book_advisor import BookAdvisorAgent

# Create agent
agent = BookAdvisorAgent()

# Test with your exact phrase
print("Testing: 'Tom Clancy's bibliography I know all.'\n")
result = agent.parse_author_statement("Tom Clancy's bibliography I know all.")

if result.get('action'):
    print(result['message'])
    if result.get('count'):
        print(f"Total books in library: {len(agent.get_books_read())}")
    
    # Show preferences
    prefs = agent.storage.load_preferences()
    print(f"\nFavorite authors: {prefs.get('favorite_authors', [])}")
    
    # Show some of the books added
    books = agent.get_books_read()
    print(f"\nSample of books added:")
    for book in books[:5]:
        print(f"  - {book['title']} by {book['author']}")
else:
    print("No action taken - pattern not recognized")
