"""
Example usage of the Book Advisor Agent
"""

from book_advisor import BookAdvisorAgent


def example_programmatic_usage():
    """Example of using the agent programmatically."""
    print("=" * 60)
    print("PROGRAMMATIC USAGE EXAMPLE")
    print("=" * 60)
    
    # Create agent
    agent = BookAdvisorAgent()
    
    # Mark some books as read
    print("\n1. Marking books as read...")
    print(agent.mark_book_as_read("1984", "George Orwell", rating=5))
    print(agent.mark_book_as_read("Dune", "Frank Herbert", rating=4))
    print(agent.mark_book_as_read("The Hobbit", "J.R.R. Tolkien", rating=5))
    
    # Update preferences
    print("\n2. Updating preferences...")
    agent.update_preferences(
        favorite_genres=["Science Fiction", "Fantasy"],
        favorite_authors=["Isaac Asimov", "Ursula K. Le Guin"]
    )
    print("[OK] Preferences updated!")
    
    # Get recommendations
    print("\n3. Getting recommendations...")
    result = agent.get_recommendation("I want epic fantasy with magic systems")
    
    print(f"\n{result['reasoning']}")
    print("\nRecommendations:\n")
    for i, book in enumerate(result['recommendations'], 1):
        print(f"{i}. {book['title']} by {book['author']}")
        if book['year']:
            print(f"   Published: {book['year']}")
        print()
    
    # View stats
    print("\n4. Reading statistics...")
    stats = agent.get_reading_stats()
    print(f"Books read: {stats['total_books_read']}")
    print(f"Recommendations given: {stats['total_recommendations_given']}")
    if stats['average_rating'] > 0:
        print(f"Average rating: {stats['average_rating']}/5")


def example_interactive():
    """Example of running the interactive session."""
    print("\n" + "=" * 60)
    print("INTERACTIVE MODE")
    print("=" * 60)
    print("\nStarting interactive session...")
    print("(Type 'quit' to exit)\n")
    
    agent = BookAdvisorAgent()
    agent.interactive_session()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        example_interactive()
    else:
        example_programmatic_usage()
        
        print("\n" + "=" * 60)
        print("To try interactive mode, run:")
        print("  python example_usage.py --interactive")
        print("=" * 60)
