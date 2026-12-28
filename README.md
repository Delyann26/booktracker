# BookTracker

BookTracker is a Python command-line application for finding books through the [Open Library](https://openlibrary.org/) API and managing a personal reading library. It stores books, reading status, progress, and ratings in a local SQLite database.

## Features

- Search Open Library for books by title.
- Add books to your personal library using an Open Library work ID.
- View an individual library entry or list your saved books.
- Track reading status and current page.
- Rate books from 1 to 5.
- Remove books from your personal library.
- Persist data locally in SQLite.

## Requirements

- Python 3.12 or newer
- Internet connection for `search` and `add`

## Installation

Clone the repository and open its directory:

```bash
git clone <your-repository-url>
cd booktracker
```

Create and activate a virtual environment:

**Windows (Git Bash):**

```bash
python -m venv .venv
source .venv/Scripts/activate
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install BookTracker in editable mode:

```bash
python -m pip install -e .
```

The installation exposes the `booktracker` terminal command when your `pyproject.toml` includes:

```toml
[project.scripts]
booktracker = "booktracker.cli:main"
```

Verify the installation:

```bash
booktracker --help
```

## Usage

Start by searching for a book:

```bash
booktracker search "The Hobbit" --limit 5
```

Copy a **work ID** (`OL...W`) from the results and use it in the commands below. Replace `OL123W` with the actual ID.

| Command | Description |
| --- | --- |
| `booktracker search "The Hobbit" --limit 5` | Search Open Library (limit defaults to 10). |
| `booktracker add OL123W` | Add a book to your personal library. |
| `booktracker list` | Display all saved library entries. |
| `booktracker show OL123W` | Show details for one saved book. |
| `booktracker progress OL123W 150` | Update the current page. |
| `booktracker status OL123W reading` | Change the reading status. |
| `booktracker rate OL123W 5` | Set a rating from 1 to 5. |
| `booktracker remove OL123W` | Remove a book from the personal library. |

Supported reading statuses:

- `want_to_read`
- `reading`
- `completed`
- `paused`
- `dropped`

The `remove` command removes the library entry while retaining the book's metadata in the `books` table.

## How it works

BookTracker is organized into a few focused modules:

```text
src/booktracker/
├── api_client.py   # Open Library API requests
├── parsers.py      # Convert API responses to Book objects
├── models.py       # Book, LibraryEntry, ReadingStatus
├── database.py     # SQLite connection and schema setup
├── repository.py   # Database read/write operations
├── library.py      # Application logic
└── cli.py          # argparse commands and terminal output
```

The CLI calls the `Library` service, which coordinates operations through `BookRepository`. The repository persists data in two SQLite tables: `books` and `library_entries`.

## Data storage

The current version stores its SQLite database at:

```text
data/booktracker.db
```

**Note:** This path is relative to the directory from which you run `booktracker`. Run commands from the same directory to use the same library. The database and its parent directory are created automatically when needed.

## Testing

Run the test suite from the repository root:

```bash
python -m pytest -v
```

Run a specific test file:

```bash
python -m pytest tests/test_repository.py -v
```

Some API integration tests make real HTTP requests to Open Library and require an internet connection.

## Current limitations

- Adding a book already stored in the `books` table can produce a duplicate-key error, including when re-adding a previously removed book.
- The database path depends on the current working directory.
- Search and add operations depend on the availability of the Open Library API.

## Technologies

Python · SQLite (`sqlite3`) · Requests · argparse · pytest · Open Library API