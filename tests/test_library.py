
import sqlite3
import tempfile
from pathlib import Path

import pytest

from booktracker.database import initialize_database
from booktracker.library import Library
from booktracker.models import Book, LibraryEntry, ReadingStatus
from booktracker.repository import BookRepository


def test_add_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)
        library = Library(repository)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)

        saved_book = repository.get_book(book.id)
        entry = library.get_entry(book.id)

        assert saved_book == book
        assert entry is not None
        assert entry.book == book
        assert entry.status == ReadingStatus.WANT_TO_READ
        assert entry.current_page == 0
        assert entry.rating is None


def test_add_duplicate_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)

        with pytest.raises(sqlite3.IntegrityError):
            library.add_book(book)

        assert len(library.list_entries()) == 1


def test_get_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)
        entry = library.get_entry(book.id)

        assert entry is not None
        assert entry.book == book
        assert entry.status == ReadingStatus.WANT_TO_READ


def test_get_nonexistent_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        assert library.get_entry("NONEXISTENT") is None


def test_list_entries():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book1 = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        book2 = Book("OL456W", "1984", ("George Orwell",), 1949)

        library.add_book(book1)
        library.add_book(book2)

        entries = library.list_entries()

        assert len(entries) == 2

        book_ids = {entry.book.id for entry in entries}

        assert book_ids == {"OL123W", "OL456W"}


def test_update_progress():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)
        library.update_progress(book.id, 150)

        entry = library.get_entry(book.id)

        assert entry is not None
        assert entry.current_page == 150
        assert entry.status == ReadingStatus.WANT_TO_READ


def test_update_progress_invalid():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)

        with pytest.raises(ValueError):
            library.update_progress(book.id, -10)

        entry = library.get_entry(book.id)

        assert entry is not None
        assert entry.current_page == 0


def test_change_status():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)
        library.change_status(book.id, ReadingStatus.COMPLETED)

        entry = library.get_entry(book.id)

        assert entry is not None
        assert entry.status == ReadingStatus.COMPLETED


def test_rate_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)
        library.rate_book(book.id, 5)

        entry = library.get_entry(book.id)

        assert entry is not None
        assert entry.rating == 5


def test_rate_book_invalid():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)

        with pytest.raises(ValueError):
            library.rate_book(book.id, 6)

        entry = library.get_entry(book.id)

        assert entry is not None
        assert entry.rating is None


def test_remove_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)
        library = Library(repository)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        library.add_book(book)
        library.remove_book(book.id)

        assert library.get_entry(book.id) is None
        assert repository.get_book(book.id) == book
        assert library.list_entries() == []


def test_update_nonexistent_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        library = Library(BookRepository(db_path))

        with pytest.raises(ValueError):
            library.update_progress("NONEXISTENT", 100)

        with pytest.raises(ValueError):
            library.change_status("NONEXISTENT", ReadingStatus.READING)

        with pytest.raises(ValueError):
            library.rate_book("NONEXISTENT", 4)


def test_atomic_add_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)
        library = Library(repository)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        # Create a trigger that makes inserting a library entry fail.
        connection = sqlite3.connect(db_path)

        connection.execute(
            """
            CREATE TRIGGER reject_library_entry
            BEFORE INSERT ON library_entries
            BEGIN
                SELECT RAISE(ABORT, 'Library entry rejected');
            END;
            """
        )

        connection.commit()
        connection.close()

        with pytest.raises(sqlite3.IntegrityError):
            library.add_book(book)

        # Both insertions should have been rolled back.
        assert repository.get_book(book.id) is None
        assert library.get_entry(book.id) is None
