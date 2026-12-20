import pytest
from booktracker.models import Book
from dataclasses import FrozenInstanceError

book_data_parameters = ["OL219602W", "The Hobbit", ("J. R. R. Tolkien",), 1937]


def test_book_creation():
    book = Book(*book_data_parameters)
    assert book.id == "OL219602W"
    assert book.title == "The Hobbit"
    assert book.authors == ("J. R. R. Tolkien",)
    assert book.first_publish_year == 1937


def test_book_immutability():
    book = Book(*book_data_parameters)

    with pytest.raises(FrozenInstanceError):
        book.title = "Lord of the Rings"


def test_book_equality():
    book = Book(*book_data_parameters)
    book_copy = Book(*book_data_parameters)

    assert book == book_copy
