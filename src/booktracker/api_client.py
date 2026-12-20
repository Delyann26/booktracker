import requests


def search_books(title: str, limit: int = 10) -> list[dict]:
    if not title.strip():
        raise ValueError("Error: Title cannot be empty")
    if limit <= 0:
        raise ValueError("Error: Limit value must be positive")

    params = {"title": title, "limit": limit}
    response = requests.get("https://openlibrary.org/search.json", params=params, timeout=10)
    response.raise_for_status()
    return response.json()["docs"]
