from dataclasses import dataclass


@dataclass(frozen=True)
class Book:
    id: str
    title: str
    authors: tuple[str, ...]
    first_publish_year: int | None


