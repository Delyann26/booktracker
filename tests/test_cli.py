
import io
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

from booktracker.cli import main
from booktracker.database import initialize_database
from booktracker.library import Library
from booktracker.models import Book, ReadingStatus
from booktracker.repository import BookRepository


def test_progress_command():
    with tempfile.TemporaryDirectory() as directory:
        old_directory = Path.cwd()
        old_argv = sys.argv[:]

        try:
            os.chdir(directory)

            db_path = Path("data/booktracker.db")
            initialize_database(db_path)

            library = Library(BookRepository(db_path))
            book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
            library.add_book(book)

            sys.argv = ["booktracker", "progress", book.id, "150"]

            output = io.StringIO()

            with redirect_stdout(output):
                main()

            entry = library.get_entry(book.id)

            assert entry is not None
            assert entry.current_page == 150
            assert "successfully" in output.getvalue()

        finally:
            sys.argv = old_argv
            os.chdir(old_directory)


def test_status_command():
    with tempfile.TemporaryDirectory() as directory:
        old_directory = Path.cwd()
        old_argv = sys.argv[:]

        try:
            os.chdir(directory)

            db_path = Path("data/booktracker.db")
            initialize_database(db_path)

            library = Library(BookRepository(db_path))
            book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
            library.add_book(book)

            sys.argv = ["booktracker", "status", book.id, "completed"]

            output = io.StringIO()

            with redirect_stdout(output):
                main()

            entry = library.get_entry(book.id)

            assert entry is not None
            assert entry.status == ReadingStatus.COMPLETED
            assert "successfully" in output.getvalue()

        finally:
            sys.argv = old_argv
            os.chdir(old_directory)


def test_rate_command():
    with tempfile.TemporaryDirectory() as directory:
        old_directory = Path.cwd()
        old_argv = sys.argv[:]

        try:
            os.chdir(directory)

            db_path = Path("data/booktracker.db")
            initialize_database(db_path)

            library = Library(BookRepository(db_path))
            book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
            library.add_book(book)

            sys.argv = ["booktracker", "rate", book.id, "5"]

            output = io.StringIO()

            with redirect_stdout(output):
                main()

            entry = library.get_entry(book.id)

            assert entry is not None
            assert entry.rating == 5
            assert "successfully" in output.getvalue()

        finally:
            sys.argv = old_argv
            os.chdir(old_directory)


def test_remove_command():
    with tempfile.TemporaryDirectory() as directory:
        old_directory = Path.cwd()
        old_argv = sys.argv[:]

        try:
            os.chdir(directory)

            db_path = Path("data/booktracker.db")
            initialize_database(db_path)

            repository = BookRepository(db_path)
            library = Library(repository)

            book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
            library.add_book(book)

            sys.argv = ["booktracker", "remove", book.id]

            output = io.StringIO()

            with redirect_stdout(output):
                main()

            assert library.get_entry(book.id) is None
            assert repository.get_book(book.id) == book
            assert "removed" in output.getvalue()

        finally:
            sys.argv = old_argv
            os.chdir(old_directory)


def test_progress_nonexistent_book():
    with tempfile.TemporaryDirectory() as directory:
        old_directory = Path.cwd()
        old_argv = sys.argv[:]

        try:
            os.chdir(directory)
            sys.argv = ["booktracker", "progress", "NONEXISTENT", "100"]

            output = io.StringIO()

            with redirect_stdout(output):
                main()

            assert "not in the library" in output.getvalue()

        finally:
            sys.argv = old_argv
            os.chdir(old_directory)


def test_invalid_rating():
    with tempfile.TemporaryDirectory() as directory:
        old_directory = Path.cwd()
        old_argv = sys.argv[:]

        try:
            os.chdir(directory)

            db_path = Path("data/booktracker.db")
            initialize_database(db_path)

            library = Library(BookRepository(db_path))
            book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
            library.add_book(book)

            sys.argv = ["booktracker", "rate", book.id, "6"]

            output = io.StringIO()

            with redirect_stdout(output):
                main()

            entry = library.get_entry(book.id)

            assert entry is not None
            assert entry.rating is None
            assert "Error:" in output.getvalue()

        finally:
            sys.argv = old_argv
            os.chdir(old_directory)
