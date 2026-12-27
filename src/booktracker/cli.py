import argparse
from pathlib import Path

from .database import initialize_database
from .repository import BookRepository
from .library import Library


def main() -> None:
    parser = argparse.ArgumentParser(prog="booktracker", description="Manage your personal book library")
    subparsers = parser.add_subparsers(dest="command", required=True)

    show_parser = subparsers.add_parser(
        "show",
        help="Show information about a saved book",
    )
    show_parser.add_argument("book_id", type=str)

    list_parser = subparsers.add_parser("list", help="List all saved books")

    args = parser.parse_args()

    db_path = Path("data/booktracker.db")
    initialize_database(db_path)
    repository = BookRepository(db_path)
    library = Library(repository)

    match args.command:
        case "show":
            entry = library.get_entry(args.book_id)
            if entry is None:
                print("Book not found in libray")
            else:
                print(entry)
        case "list":
            try:
                entries = library.list_entries()
                if not entries:
                    print("Your library is empty!")
                else:
                    for entry in entries:
                        print(entry)
                        print()
            except ValueError as exc:
                print(exc)
