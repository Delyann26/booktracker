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


def test_update_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.WANT_TO_READ)

        repository.add_book(book)
        repository.add_entry(entry)

        entry.status = ReadingStatus.READING
        entry.current_page = 150
        entry.rating = 4

        repository.update_entry(entry)

        retrieved_entry = repository.get_entry(book.id)

        assert retrieved_entry is not None
        assert retrieved_entry.status == ReadingStatus.READING
        assert retrieved_entry.current_page == 150
        assert retrieved_entry.rating == 4


def test_update_nonexistent_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.READING, 100, 4)

        repository.add_book(book)

        # The library entry has not been inserted.
        repository.update_entry(entry)

        assert repository.get_entry(book.id) is None


def test_update_entry_remove_rating():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.COMPLETED, 300, 5)

        repository.add_book(book)
        repository.add_entry(entry)

        entry.rating = None
        repository.update_entry(entry)

        retrieved_entry = repository.get_entry(book.id)

        assert retrieved_entry is not None
        assert retrieved_entry.rating is None
        assert retrieved_entry.status == ReadingStatus.COMPLETED
        assert retrieved_entry.current_page == 300


def test_remove_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.READING, 100, 4)

        repository.add_book(book)
        repository.add_entry(entry)

        repository.remove_entry(book.id)

        assert repository.get_entry(book.id) is None
        assert repository.get_book(book.id) == book


def test_remove_nonexistent_entry():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        repository.remove_entry("NONEXISTENT")

        assert repository.get_entry("NONEXISTENT") is None


def test_remove_entry_preserves_other_entries():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book1 = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        book2 = Book("OL456W", "1984", ("George Orwell",), 1949)

        entry1 = LibraryEntry(book1, ReadingStatus.READING, 100, 4)
        entry2 = LibraryEntry(book2, ReadingStatus.COMPLETED, 300, 5)

        repository.add_book(book1)
        repository.add_book(book2)

        repository.add_entry(entry1)
        repository.add_entry(entry2)

        repository.remove_entry(book1.id)

        assert repository.get_entry(book1.id) is None

        remaining_entry = repository.get_entry(book2.id)

        assert remaining_entry is not None
        assert remaining_entry.book == book2
        assert remaining_entry.status == ReadingStatus.COMPLETED
        assert remaining_entry.current_page == 300
        assert remaining_entry.rating == 5



def test_list_entries_empty():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        entries = repository.list_entries()

        assert entries == []


def test_list_entries_single():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        entry = LibraryEntry(book, ReadingStatus.READING, 150, 4)

        repository.add_book(book)
        repository.add_entry(entry)

        entries = repository.list_entries()

        assert len(entries) == 1
        assert entries[0].book == book
        assert entries[0].status == ReadingStatus.READING
        assert entries[0].current_page == 150
        assert entries[0].rating == 4


def test_list_entries_multiple():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book1 = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        book2 = Book("OL456W", "1984", ("George Orwell",), 1949)
        book3 = Book("OL789W", "Test Book", ("Author One", "Author Two"), None)

        entry1 = LibraryEntry(book1, ReadingStatus.READING, 150, 4)
        entry2 = LibraryEntry(book2, ReadingStatus.COMPLETED, 300, 5)
        entry3 = LibraryEntry(book3, ReadingStatus.WANT_TO_READ)

        repository.add_book(book1)
        repository.add_book(book2)
        repository.add_book(book3)

        repository.add_entry(entry1)
        repository.add_entry(entry2)
        repository.add_entry(entry3)

        entries = repository.list_entries()

        assert len(entries) == 3

        entries_by_id = {entry.book.id: entry for entry in entries}

        assert entries_by_id["OL123W"].book == book1
        assert entries_by_id["OL123W"].status == ReadingStatus.READING
        assert entries_by_id["OL123W"].current_page == 150
        assert entries_by_id["OL123W"].rating == 4

        assert entries_by_id["OL456W"].book == book2
        assert entries_by_id["OL456W"].status == ReadingStatus.COMPLETED
        assert entries_by_id["OL456W"].current_page == 300
        assert entries_by_id["OL456W"].rating == 5

        assert entries_by_id["OL789W"].book == book3
        assert entries_by_id["OL789W"].status == ReadingStatus.WANT_TO_READ
        assert entries_by_id["OL789W"].current_page == 0
        assert entries_by_id["OL789W"].rating is None


def test_list_entries_after_remove():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        repository = BookRepository(db_path)

        book1 = Book("OL123W", "The Hobbit", ("J. R. R. Tolkien",), 1937)
        book2 = Book("OL456W", "1984", ("George Orwell",), 1949)

        entry1 = LibraryEntry(book1, ReadingStatus.READING, 150, 4)
        entry2 = LibraryEntry(book2, ReadingStatus.COMPLETED, 300, 5)

        repository.add_book(book1)
        repository.add_book(book2)

        repository.add_entry(entry1)
        repository.add_entry(entry2)

        repository.remove_entry(book1.id)

        entries = repository.list_entries()

        assert len(entries) == 1
        assert entries[0].book == book2
        assert entries[0].status == ReadingStatus.COMPLETED
        assert entries[0].current_page == 300
        assert entries[0].rating == 5

        assert repository.get_book(book1.id) == book1
