import re

from .models import Book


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


def parse_work_entry(book_entry: dict, author_names: tuple[str, ...]) -> Book:
    return Book(
        book_entry["key"].removeprefix("/works/"),
        book_entry["title"],
        author_names,
        parse_publication_year(book_entry.get("first_publish_date")),
    )


def parse_publication_year(date: str | None) -> int | None:
    if date is None or not date.strip():
        return None

    # Match ISO-style dates and year-only values.
    match = re.match(r"^(\d{4})(?:$|[-/])", date.strip())

    if match:
        return int(match.group(1))

    # Match dates such as "September 21, 1937" or "Sep 1937".
    match = re.search(r"\b(\d{4})\b", date)

    if match:
        return int(match.group(1))

    return None
