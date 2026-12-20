import sqlite3
from contextlib import closing
from pathlib import Path


def open_connection(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(db_path: str | Path) -> None:
    command1 = """CREATE TABLE IF NOT EXISTS
    books(id TEXT PRIMARY KEY, title TEXT NOT NULL, authors_json TEXT NOT NULL, first_publish_year INTEGER)
    """
    command2 = """CREATE TABLE IF NOT EXISTS
    library_entries(book_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL CHECK (
                        status IN ('want_to_read', 'reading', 'completed', 'paused', 'dropped')
                    ),
                    current_page INTEGER NOT NULL DEFAULT 0 CHECK (current_page >= 0),
                    rating INTEGER CHECK (rating IS NULL OR (rating BETWEEN 1 AND 5)),
                    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE)
    """
    with closing(open_connection(db_path)) as connection, connection:
        connection.execute("BEGIN")
        connection.execute(command1)
        connection.execute(command2)


