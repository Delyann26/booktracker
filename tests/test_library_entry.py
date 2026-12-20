import pytest

from booktracker.models import Book, LibraryEntry, ReadingStatus


@pytest.fixture
def book() -> Book:
    return Book(
        id="OL219602W",
        title="The Hobbit",
        authors=("J. R. R. Tolkien",),
        first_publish_year=1937,
    )


def test_entry_creation(book: Book):
    entry = LibraryEntry(book)

    assert entry.book is book
    assert entry.status is ReadingStatus.WANT_TO_READ
    assert entry.current_page == 0
    assert entry.rating is None


def test_entry_custom_initialization(book: Book):
    entry = LibraryEntry(
        book,
        status=ReadingStatus.READING,
        current_page=120,
        rating=4,
    )

    assert entry.book is book
    assert entry.status is ReadingStatus.READING
    assert entry.current_page == 120
    assert entry.rating == 4


def test_book_read_only(book: Book):
    entry = LibraryEntry(book)

    another_book = Book(
        id="OL123456W",
        title="Another Book",
        authors=("Another Author",),
        first_publish_year=2000,
    )

    with pytest.raises(AttributeError):
        entry.book = another_book

    assert entry.book is book


@pytest.mark.parametrize("page", [0, 1, 50, 120, 500])
def test_valid_progress(book: Book, page: int):
    entry = LibraryEntry(book)

    entry.current_page = page

    assert entry.current_page == page


@pytest.mark.parametrize("page", [-1, -10, -100])
def test_negative_progress(book: Book, page: int):
    entry = LibraryEntry(book)

    with pytest.raises(ValueError):
        entry.current_page = page


def test_invalid_progress_preserves_state(book: Book):
    entry = LibraryEntry(book, current_page=120)

    with pytest.raises(ValueError):
        entry.current_page = -10

    assert entry.current_page == 120


def test_invalid_initial_progress(book: Book):
    with pytest.raises(ValueError):
        LibraryEntry(book, current_page=-1)


@pytest.mark.parametrize("rating", [1, 2, 3, 4, 5])
def test_valid_rating(book: Book, rating: int):
    entry = LibraryEntry(book)

    entry.rating = rating

    assert entry.rating == rating


@pytest.mark.parametrize("rating", [-10, -1, 0, 6, 10])
def test_invalid_rating(book: Book, rating: int):
    entry = LibraryEntry(book)

    with pytest.raises(ValueError):
        entry.rating = rating


def test_invalid_rating_preserves_state(book: Book):
    entry = LibraryEntry(book, rating=4)

    with pytest.raises(ValueError):
        entry.rating = 10

    assert entry.rating == 4


def test_invalid_initial_rating(book: Book):
    with pytest.raises(ValueError):
        LibraryEntry(book, rating=6)


def test_remove_rating(book: Book):
    entry = LibraryEntry(book, rating=5)

    entry.rating = None

    assert entry.rating is None


def test_status_change(book: Book):
    entry = LibraryEntry(book)

    entry.status = ReadingStatus.READING
    assert entry.status is ReadingStatus.READING

    entry.status = ReadingStatus.COMPLETED
    assert entry.status is ReadingStatus.COMPLETED


@pytest.mark.parametrize("status", list(ReadingStatus))
def test_all_reading_statuses(book: Book, status: ReadingStatus):
    entry = LibraryEntry(book, status=status)

    assert entry.status is status


def test_status_change_preserves_other_attributes(book: Book):
    entry = LibraryEntry(book, current_page=100, rating=4)

    entry.status = ReadingStatus.PAUSED

    assert entry.status is ReadingStatus.PAUSED
    assert entry.current_page == 100
    assert entry.rating == 4
    assert entry.book is book
