import pytest

from booktracker.api_client import (
    search_books,
    get_book_by_id,
    get_author_by_id,
    get_work_author_names,
)


def test_get_book_by_id_empty():
    with pytest.raises(ValueError):
        get_book_by_id("")


def test_get_book_by_id_whitespace():
    with pytest.raises(ValueError):
        get_book_by_id("   ")


def test_get_author_by_id_empty():
    with pytest.raises(ValueError):
        get_author_by_id("")


def test_get_author_by_id_whitespace():
    with pytest.raises(ValueError):
        get_author_by_id("   ")


def test_get_book_by_id():
    search_results = search_books("The Hobbit", 1)

    assert len(search_results) > 0

    book_id = search_results[0]["key"].removeprefix("/works/")
    work = get_book_by_id(book_id)

    assert isinstance(work, dict)
    assert work["key"] == f"/works/{book_id}"
    assert isinstance(work["title"], str)


def test_get_author_by_id():
    search_results = search_books("The Hobbit", 1)
    book_id = search_results[0]["key"].removeprefix("/works/")

    work = get_book_by_id(book_id)

    assert work.get("authors")

    author_id = work["authors"][0]["author"]["key"].removeprefix("/authors/")
    author = get_author_by_id(author_id)

    assert isinstance(author, dict)
    assert isinstance(author["name"], str)
    assert author["name"]


def test_get_work_author_names():
    search_results = search_books("The Hobbit", 1)
    book_id = search_results[0]["key"].removeprefix("/works/")

    work = get_book_by_id(book_id)
    author_names = get_work_author_names(work)

    assert isinstance(author_names, tuple)
    assert len(author_names) > 0

    for name in author_names:
        assert isinstance(name, str)
        assert name


def test_get_work_author_names_empty():
    work = {"authors": []}

    author_names = get_work_author_names(work)

    assert author_names == ()
