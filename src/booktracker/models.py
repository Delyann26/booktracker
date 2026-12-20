from dataclasses import dataclass


@dataclass(frozen=True)
class Book:
    id: str
    title: str
    authors: tuple[str, ...]
    first_publish_year: int | None


def parse_books_entries(book_entries: list[dict]) -> list[Book]:
    return [
        Book(
            book_entry["key"].removeprefix("/works/"),
            book_entry["title"],
            tuple(book_entry.get("author_name", [])),
            book_entry.get("first_publish_year"),
        )
        for book_entry in book_entries
    ]
