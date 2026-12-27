from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class Book:
    id: str
    title: str
    authors: tuple[str, ...]
    first_publish_year: int | None


class ReadingStatus(Enum):
    WANT_TO_READ = "want_to_read"
    READING = "reading"
    COMPLETED = "completed"
    PAUSED = "paused"
    DROPPED = "dropped"


class LibraryEntry:
    def __init__(
        self,
        book: Book,
        status: ReadingStatus = ReadingStatus.WANT_TO_READ,
        current_page: int = 0,
        rating: int | None = None,
    ) -> None:
        self._book = book
        self.status = status
        self.current_page = current_page
        self.rating = rating

    @property
    def book(self) -> Book:
        return self._book

    @property
    def current_page(self) -> int:
        return self._current_page

    @current_page.setter
    def current_page(self, current_page: int) -> None:
        if current_page < 0:
            raise ValueError("Error: Books pages must be non-negative")
        self._current_page = current_page

    @property
    def rating(self) -> int | None:
        return self._rating

    @rating.setter
    def rating(self, rating: int | None) -> None:
        if rating is None:
            self._rating = None
        elif 1 <= rating <= 5:
            self._rating = rating
        else:
            raise ValueError("Error: Invalid rating value")

    def __str__(self) -> str:
        return (
            f"Title: {self.book.title}\n"
            f"Authors: {', '.join(self.book.authors)}\n"
            f"Published: {self.book.first_publish_year or 'Unknown'}\n"
            f"Status: {self.status.value}\n"
            f"Current page: {self.current_page}\n"
            f"Rating: {self.rating if self.rating is not None else 'Not rated'}"
    )