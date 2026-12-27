from .models import Book, LibraryEntry, ReadingStatus
from .repository import BookRepository


class Library:
    def __init__(self, repository: BookRepository) -> None:
        self._repository = repository

    def add_book(self, book: Book) -> None:
        self._repository.add_book_with_entry(book)

    def get_entry(self, book_id: str) -> LibraryEntry | None:
        return self._repository.get_entry(book_id)

    def list_entries(self) -> list[LibraryEntry]:
        return self._repository.list_entries()

    def update_progress(self, book_id: str, current_page: int) -> None:
        entry = self.get_entry(book_id)
        if entry is None:
            raise ValueError(f"Book with id {book_id!r} is not in the library")
        entry.current_page = current_page
        self._repository.update_entry(entry)

    def change_status(self, book_id: str, status: ReadingStatus) -> None:
        entry = self.get_entry(book_id)
        if entry is None:
            raise ValueError(f"Book with id {book_id!r} is not in the library")
        entry.status = status
        self._repository.update_entry(entry)

    def rate_book(self, book_id: str, rating: int | None) -> None:
        entry = self.get_entry(book_id)
        if entry is None:
            raise ValueError(f"Book with id {book_id!r} is not in the library")
        entry.rating = rating
        self._repository.update_entry(entry)

    def remove_book(self, book_id: str) -> None:
        self._repository.remove_entry(book_id)