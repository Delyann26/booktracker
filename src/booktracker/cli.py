import argparse
import sqlite3
from pathlib import Path
from requests import RequestException


from .api_client import search_books, get_book_by_id, get_author_by_id, get_work_author_names
from .database import initialize_database
from .library import Library, ReadingStatus
from .parsers import parse_books_entries, parse_work_entry
from .repository import BookRepository


def main() -> None:
    parser = argparse.ArgumentParser(prog="booktracker", description="Manage your personal book library")
    subparsers = parser.add_subparsers(dest="command", required=True)
    show_parser = subparsers.add_parser(
        "show",
        help="Show information about a saved book",
    )
    show_parser.add_argument("book_id", type=str)

    subparsers.add_parser("list", help="List all saved books")

    search_parser = subparsers.add_parser("search", help="Search for books on Open Library")
    search_parser.add_argument("title", type=str)
    search_parser.add_argument("--limit", type=int, default=10)

    add_parser = subparsers.add_parser("add", help="Add new books books")
    add_parser.add_argument("book_id", type=str)

    progress_parser = subparsers.add_parser("progress", help="Change current page of book")
    progress_parser.add_argument("book_id", type=str)
    progress_parser.add_argument("current_page", type=int)

    status_parser = subparsers.add_parser(
        "status",
        help="Change a book's reading status",
    )
    status_parser.add_argument("book_id", type=str)
    status_parser.add_argument(
        "status",
        type=str,
        choices=[status.value for status in ReadingStatus],
    )

    rate_parser = subparsers.add_parser(
        "rate",
        help="Rate a book from 1 to 5",
    )
    rate_parser.add_argument("book_id", type=str)
    rate_parser.add_argument("rating", type=int)

    remove_parser = subparsers.add_parser(
        "remove",
        help="Remove a book from your personal library",
    )
    remove_parser.add_argument("book_id", type=str)

    args = parser.parse_args()

    db_path = Path("data/booktracker.db")
    initialize_database(db_path)
    repository = BookRepository(db_path)
    library = Library(repository)
    try:
        match args.command:
            case "show":
                entry = library.get_entry(args.book_id)
                if entry is None:
                    print("Book not found in libray")
                else:
                    print(entry)
            case "list":
                entries = library.list_entries()
                if not entries:
                    print("Your library is empty!")
                else:
                    for entry in entries:
                        print(entry)
                        print()
            case "search":
                books = parse_books_entries(search_books(args.title, args.limit))
                for book in books:
                    print(book)
                    print()
            case "add":
                book_entry = get_book_by_id(args.book_id)
                author_names = get_work_author_names(book_entry)
                book = parse_work_entry(book_entry, author_names)
                library.add_book(book)
                print(f"Book {book.title} by {book.authors} added successfully")
            case "remove":
                library.remove_book(args.book_id)
                print("Book removed successfully")
            case "progress":
                library.update_progress(args.book_id, args.current_page)
                print("Current page updated successfully!")
            case "status":
                library.change_status(args.book_id, ReadingStatus(args.status))
                print("Reading status updated successfully!")
            case "rate":
                library.rate_book(args.book_id, args.rating)
                print("Book rating updated successfully")
            case _:
                print("Invalid command")
    except (ValueError, sqlite3.Error, RequestException) as exc:
        print(f"Error: {exc}")
