import requests


def search_books(title: str, limit: int = 10) -> list[dict]:
    if not title.strip():
        raise ValueError("Title cannot be empty")
    if limit <= 0:
        raise ValueError("Limit value must be positive")

    params = {"title": title, "limit": limit}
    response = requests.get("https://openlibrary.org/search.json", params=params, timeout=10)
    response.raise_for_status()
    return response.json()["docs"]


def get_book_by_id(book_id: str) -> dict:
    if not book_id.strip():
        raise ValueError("Book ID cannot be empty!")
    response = requests.get(f"https://openlibrary.org/works/{book_id}.json", timeout=10)
    response.raise_for_status()

    return response.json()


def get_author_by_id(author_id: str) -> dict:
    if not author_id.strip():
        raise ValueError("Author ID cannot be empty!")
    response = requests.get(f"https://openlibrary.org/authors/{author_id}.json", timeout=10)
    response.raise_for_status()
    return response.json()


def get_work_author_names(work: dict) -> tuple[str, ...]:
    author_names = []

    for author_reference in work.get("authors", []):
        author_id = author_reference["author"]["key"].removeprefix("/authors/")
        author_data = get_author_by_id(author_id)
        author_names.append(author_data["name"])

    return tuple(author_names)