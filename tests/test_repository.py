import sqlite3
import tempfile
from pathlib import Path

import pytest

from booktracker.database import initialize_database
from booktracker.models import Book, LibraryEntry, ReadingStatus
from booktracker.repository import BookRepository


def test_add_and_get_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book(
            id="OL123W",
            title="The Hobbit",
            authors=("J. R. R. Tolkien",),
            first_publish_year=1937,
        )

        repository.add_book(book)
        retrieved_book = repository.get_book(book.id)

        assert retrieved_book is not None
        assert retrieved_book == book


def test_get_nonexistent_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        result = repository.get_book("NONEXISTENT")

        assert result is None


def test_duplicate_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book(
            id="OL123W",
            title="The Hobbit",
            authors=("J. R. R. Tolkien",),
            first_publish_year=1937,
        )

        repository.add_book(book)

        with pytest.raises(sqlite3.IntegrityError):
            repository.add_book(book)


def test_multiple_authors():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book(
            id="OL456W",
            title="Test Book",
            authors=("Author One", "Author Two", "Author Three"),
            first_publish_year=2020,
        )

        repository.add_book(book)
        retrieved_book = repository.get_book(book.id)

        assert retrieved_book is not None
        assert retrieved_book.authors == book.authors
        assert isinstance(retrieved_book.authors, tuple)


def test_book_without_year():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book(
            id="OL789W",
            title="Unknown Publication",
            authors=("Unknown Author",),
            first_publish_year=None,
        )

        repository.add_book(book)
        retrieved_book = repository.get_book(book.id)

        assert retrieved_book is not None
        assert retrieved_book.first_publish_year is None
        assert retrieved_book == book



def test_add_and_get_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.READING, 150, 4)

        repository.add_book(book)
        repository.add_entry(entry)

        retrieved_entry = repository.get_entry(book.id)

        assert retrieved_entry is not None
        assert retrieved_entry.book == entry.book
        assert retrieved_entry.status == entry.status
        assert retrieved_entry.current_page == entry.current_page
        assert retrieved_entry.rating == entry.rating


def test_get_nonexistent_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        result = repository.get_entry("NONEXISTENT")

        assert result is None


def test_book_without_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)

        repository.add_book(book)

        result = repository.get_entry(book.id)

        assert result is None


def test_duplicate_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.READING, 100, 3)

        repository.add_book(book)
        repository.add_entry(entry)

        with pytest.raises(sqlite3.IntegrityError):
            repository.add_entry(entry)


def test_entry_without_existing_book():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.WANT_TO_READ)

        # The book has NOT been added to the database.

        with pytest.raises(sqlite3.IntegrityError):
            repository.add_entry(entry)


def test_entry_without_rating():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.WANT_TO_READ)

        repository.add_book(book)
        repository.add_entry(entry)

        retrieved_entry = repository.get_entry(book.id)

        assert retrieved_entry is not None
        assert retrieved_entry.status == ReadingStatus.WANT_TO_READ
        assert retrieved_entry.current_page == 0
        assert retrieved_entry.rating is None
