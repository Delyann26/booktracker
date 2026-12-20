
import sqlite3
import tempfile
from pathlib import Path

import pytest

from booktracker.database import initialize_database


def test_database_creation():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"

        assert not db_path.exists()

        initialize_database(db_path)

        assert db_path.exists()


def test_tables_creation():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        connection = sqlite3.connect(db_path)

        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

        connection.close()

        table_names = [table[0] for table in tables]

        assert "books" in table_names
        assert "library_entries" in table_names


def test_multiple_initializations():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"

        initialize_database(db_path)

        connection = sqlite3.connect(db_path)

        connection.execute(
            """
            INSERT INTO books (id, title, authors_json)
            VALUES (?, ?, ?)
            """,
            ("OL123W", "Test Book", '["Test Author"]'),
        )

        connection.commit()
        connection.close()

        initialize_database(db_path)

        connection = sqlite3.connect(db_path)

        book = connection.execute(
            "SELECT title FROM books WHERE id = ?",
            ("OL123W",),
        ).fetchone()

        connection.close()

        assert book is not None
        assert book[0] == "Test Book"


def test_parent_directory_creation():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "data" / "books" / "booktracker.db"

        assert not db_path.parent.exists()

        initialize_database(db_path)

        assert db_path.parent.exists()
        assert db_path.exists()


def test_duplicate_book_id():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        connection = sqlite3.connect(db_path)

        connection.execute(
            """
            INSERT INTO books (id, title, authors_json)
            VALUES (?, ?, ?)
            """,
            ("OL123W", "First Book", "[]"),
        )

        connection.commit()

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO books (id, title, authors_json)
                VALUES (?, ?, ?)
                """,
                ("OL123W", "Second Book", "[]"),
            )

        connection.rollback()
        connection.close()


def test_invalid_reading_status():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        connection = sqlite3.connect(db_path)

        connection.execute(
            """
            INSERT INTO books (id, title, authors_json)
            VALUES (?, ?, ?)
            """,
            ("OL123W", "Test Book", "[]"),
        )
        connection.commit()

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO library_entries (book_id, status)
                VALUES (?, ?)
                """,
                ("OL123W", "invalid_status"),
            )

        connection.rollback()
        connection.close()


def test_negative_current_page():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        connection = sqlite3.connect(db_path)

        connection.execute(
            """
            INSERT INTO books (id, title, authors_json)
            VALUES (?, ?, ?)
            """,
            ("OL123W", "Test Book", "[]"),
        )
        connection.commit()

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO library_entries
                    (book_id, status, current_page)
                VALUES (?, ?, ?)
                """,
                ("OL123W", "reading", -10),
            )

        connection.rollback()
        connection.close()


def test_invalid_rating():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        connection = sqlite3.connect(db_path)

        connection.execute(
            """
            INSERT INTO books (id, title, authors_json)
            VALUES (?, ?, ?)
            """,
            ("OL123W", "Test Book", "[]"),
        )
        connection.commit()

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO library_entries
                    (book_id, status, rating)
                VALUES (?, ?, ?)
                """,
                ("OL123W", "reading", 6),
            )

        connection.rollback()
        connection.close()


def test_foreign_key_constraint():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        connection = sqlite3.connect(db_path)
        connection.execute("PRAGMA foreign_keys = ON")

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO library_entries (book_id, status)
                VALUES (?, ?)
                """,
                ("NONEXISTENT", "reading"),
            )

        connection.rollback()
        connection.close()


def test_cascade_delete():
    with tempfile.TemporaryDirectory() as directory:
        db_path = Path(directory) / "booktracker.db"
        initialize_database(db_path)

        connection = sqlite3.connect(db_path)
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute(
            """
            INSERT INTO books (id, title, authors_json)
            VALUES (?, ?, ?)
            """,
            ("OL123W", "Test Book", "[]"),
        )

        connection.execute(
            """
            INSERT INTO library_entries (book_id, status)
            VALUES (?, ?)
            """,
            ("OL123W", "reading"),
        )

        connection.commit()

        connection.execute(
            "DELETE FROM books WHERE id = ?",
            ("OL123W",),
        )

        entry = connection.execute(
            """
            SELECT book_id
            FROM library_entries
            WHERE book_id = ?
            """,
            ("OL123W",),
        ).fetchone()

        connection.commit()
        connection.close()

        assert entry is None
