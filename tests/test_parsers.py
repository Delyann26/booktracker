import pytest

from booktracker.models import Book
from booktracker.parsers import (
    parse_books_entries,
    parse_publication_year,
    parse_work_entry,
)


first_book_data = {
    "key": "/works/OL219602W",
    "title": "The Hobbit",
    "author_name": ["J. R. R. Tolkien"],
    "first_publish_year": 1937,
}

second_book_data = {
    "key": "/works/OL123123C",
    "title": "The Art of War",
    "author_name": ["Sun Duz"],
    "first_publish_year": 1772,
}

empty_author_book_data = {
    "key": "/works/OL219602W",
    "title": "The Hobbit",
    "first_publish_year": 1937,
}

missing_first_publish_year_data = {"key": "/works/OL123123C", "title": "The Art of War", "author_name": ["Sun Duz"]}

missing_key_data = {
    "title": "The Hobbit",
    "author_name": ["J. R. R. Tolkien"],
    "first_publish_year": 1937,
}

missing_title_data = {
    "key": "/works/OL219602W",
    "author_name": ["J. R. R. Tolkien"],
    "first_publish_year": 1937,
}


def test_parse_valid_book():
    book: Book = parse_books_entries([first_book_data])[0]

    assert book.id == "OL219602W"
    assert book.title == "The Hobbit"
    assert book.authors == ("J. R. R. Tolkien",)
    assert book.first_publish_year == 1937


def test_parse_multiple_books():
    books: list[Book] = parse_books_entries([first_book_data, second_book_data])

    assert books[0].id == "OL219602W"
    assert books[0].title == "The Hobbit"
    assert books[0].authors == ("J. R. R. Tolkien",)
    assert books[0].first_publish_year == 1937

    assert books[1].id == "OL123123C"
    assert books[1].title == "The Art of War"
    assert books[1].authors == ("Sun Duz",)
    assert books[1].first_publish_year == 1772


def test_parse_missing_authors():
    books: list[Book] = parse_books_entries([empty_author_book_data])
    assert books[0].authors == ()


def test_parse_missing_year():
    books: list[Book] = parse_books_entries([missing_first_publish_year_data])
    assert books[0].first_publish_year is None


def test_parse_empty_list():
    books: list[Book] = parse_books_entries([])
    assert not books


def test_parse_missing_key_or_title():
    with pytest.raises(KeyError):
        books: list[Book] = parse_books_entries([missing_key_data])

    with pytest.raises(KeyError):
        books: list[Book] = parse_books_entries([missing_title_data])


def test_parse_work_entry():
    work = {
        "key": "/works/OL123W",
        "title": "The Hobbit",
        "first_publish_date": "September 21, 1937",
    }

    authors = ("J. R. R. Tolkien",)

    book = parse_work_entry(work, authors)

    assert isinstance(book, Book)
    assert book.id == "OL123W"
    assert book.title == "The Hobbit"
    assert book.authors == authors
    assert book.first_publish_year == 1937


def test_parse_work_entry_without_publication_date():
    work = {
        "key": "/works/OL123W",
        "title": "Test Book",
    }

    book = parse_work_entry(work, ("Test Author",))

    assert book.first_publish_year is None
    assert book.authors == ("Test Author",)


def test_parse_work_entry_without_authors():
    work = {
        "key": "/works/OL123W",
        "title": "Test Book",
        "first_publish_date": "2000",
    }

    book = parse_work_entry(work, ())

    assert book.authors == ()
    assert book.first_publish_year == 2000


def test_parse_work_entry_missing_title():
    work = {
        "key": "/works/OL123W",
        "first_publish_date": "2000",
    }

    try:
        parse_work_entry(work, ())
        assert False, "Expected KeyError"
    except KeyError:
        pass


def test_parse_publication_year_only():
    result = parse_publication_year("1937")

    assert result == 1937


def test_parse_publication_year_iso_date():
    result = parse_publication_year("1937-09-21")

    assert result == 1937


def test_parse_publication_year_text_date():
    result = parse_publication_year("September 21, 1937")

    assert result == 1937


def test_parse_publication_year_month_and_year():
    result = parse_publication_year("Sep 1937")

    assert result == 1937


def test_parse_publication_year_uncertain():
    result = parse_publication_year("1937?")

    assert result == 1937


def test_parse_publication_year_none():
    assert parse_publication_year(None) is None


def test_parse_publication_year_empty():
    assert parse_publication_year("") is None


def test_parse_publication_year_unknown():
    assert parse_publication_year("Unknown") is None
