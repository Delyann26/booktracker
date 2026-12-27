import json
from contextlib import closing
from pathlib import Path

from .models import Book, LibraryEntry, ReadingStatus
from .database import open_connection


class BookRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)

    def add_book(self, book: Book) -> None:
        command = """
        INSERT INTO books(id, title, authors_json, first_publish_year)
        VALUES(?,?,?,?)
        """

        with closing(open_connection(self._path)) as connection, connection:
            connection.execute(command, (book.id, book.title, json.dumps(book.authors), book.first_publish_year))

    def get_book(self, book_id: str) -> Book | None:
        command = """
        SELECT id, title, authors_json, first_publish_year FROM books WHERE id = ?
        """

        with closing(open_connection(self._path)) as connection:
            row = connection.execute(command, (book_id,)).fetchone()

        if row is None:
            return None

        return Book(row[0], row[1], tuple(json.loads(row[2])), row[3])


    def add_book_with_entry(self, book: Book) -> None:
        book_command = """
            INSERT INTO books(id, title, authors_json, first_publish_year)
            VALUES (?, ?, ?, ?)
        """

        entry_command = """
            INSERT INTO library_entries(book_id, status, current_page, rating)
            VALUES (?, ?, ?, ?)
        """

        entry = LibraryEntry(book)

        with closing(open_connection(self._path)) as connection, connection:
            connection.execute(
                book_command,
                (
                    book.id,
                    book.title,
                    json.dumps(book.authors),
                    book.first_publish_year,
                ),
            )

            connection.execute(
                entry_command,
                (
                    entry.book.id,
                    entry.status.value,
                    entry.current_page,
                    entry.rating,
                ),
            )

    def add_entry(self, entry: LibraryEntry) -> None:
        command = """
        INSERT INTO library_entries(book_id, status, current_page, rating)
        VALUES(?,?,?,?)
        """

        with closing(open_connection(self._path)) as connection, connection:
            connection.execute(command, (entry.book.id, entry.status.value, entry.current_page, entry.rating))

    def get_entry(self, book_id: str) -> LibraryEntry | None:
        book = self.get_book(book_id)
        if book is None:
            return None

        command = """
        SELECT status, current_page, rating FROM library_entries WHERE book_id = ?
        """

        with closing(open_connection(self._path)) as connection:
            row = connection.execute(command, (book_id,)).fetchone()
        if row is None:
            return None

        return LibraryEntry(book, ReadingStatus(row[0]), row[1], row[2])

    def update_entry(self, entry: LibraryEntry) -> None:
        command = """
        UPDATE library_entries
        SET status = ?, current_page = ?, rating = ?
        WHERE book_id = ?
        """

        with closing(open_connection(self._path)) as connection, connection:
            connection.execute(command, (entry.status.value, entry.current_page, entry.rating, entry.book.id))

    def remove_entry(self, book_id: str) -> None:
        command = """
            DELETE FROM library_entries 
            WHERE book_id = ?
        """

        with closing(open_connection(self._path)) as connection, connection:
            connection.execute(command, (book_id,))

    def list_entries(self) -> list[LibraryEntry]:
        command = """
            SELECT * FROM library_entries
        """

        with closing(open_connection(self._path)) as connection:
            entries = connection.execute(command).fetchall()

        result = []
        for book_id, status, current_page, rating in entries:
            book = self.get_book(book_id)
            if book is None:
                raise ValueError(f"Book with ID {book_id} does not exist")
            result.append(LibraryEntry(book, ReadingStatus(status), current_page, rating))

        return result
