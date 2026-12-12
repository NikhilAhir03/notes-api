# Notes API

[![Tests](https://github.com/NikhilAhir03/notes-api/actions/workflows/tests.yml/badge.svg)](https://github.com/NikhilAhir03/notes-api/actions/workflows/tests.yml)

A REST API for creating, reading, updating and deleting notes. It's built with **FastAPI** and **SQLite**, documented with **Swagger** and tested with **pytest**.

![Swagger documentation](docs/swagger.png)

## Features

- Full CRUD for notes (create, list, get one, update, delete)
- Search by text and pagination on the list endpoint (`?q=`, `?limit=`, `?offset=`)
- Interactive Swagger documentation at `/docs`, generated automatically from the code
- Input validation: empty or blank titles are rejected with a clear error message
- Correct HTTP status codes: `201 Created`, `204 No Content`, `404 Not Found`, `422 Unprocessable Entity`
- Hand-written SQL with parameterized queries (protects against SQL injection)
- 27 automated tests, each using its own temporary database
- Continuous integration: GitHub Actions runs the tests on every push

## Tech stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Language |
| FastAPI | Web framework and Swagger docs |
| Pydantic | Request and response validation |
| SQLite (`sqlite3`) | Database |
| pytest | Testing |

## Project structure

```
notes-api/
├── app/
│   ├── main.py        # API endpoints
│   ├── database.py    # SQLite connection and table setup
│   └── schemas.py     # Pydantic models (input and output shapes)
├── tests/
│   ├── conftest.py    # Test setup: fresh database for every test
│   ├── test_notes.py  # Endpoint tests
│   └── test_search.py # Search and pagination tests
├── docs/
│   ├── openapi.json   # OpenAPI spec (open it in any Swagger tool)
│   └── swagger.png
├── .github/workflows/
│   └── tests.yml      # Runs the tests on every push (GitHub Actions)
├── requirements.txt
└── pytest.ini
```

## Getting started

```bash
git clone https://github.com/NikhilAhir03/notes-api.git
cd notes-api
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run the server:

```bash
fastapi dev app/main.py
```

Then open **http://127.0.0.1:8000/docs** to see and try every endpoint in the browser.

You can also view the API documentation without running anything: [open the spec in Swagger UI](https://petstore.swagger.io/?url=https://raw.githubusercontent.com/NikhilAhir03/notes-api/main/docs/openapi.json).

Notes are saved in `notes.db` in the project folder. To use a different file, set the `NOTES_DB_PATH` environment variable.

## Endpoints

| Method | Endpoint | Description | Success |
|--------|----------|-------------|---------|
| `POST` | `/notes` | Create a note | `201` |
| `GET` | `/notes` | List notes, with optional search and pagination | `200` |
| `GET` | `/notes/{id}` | Get one note | `200` |
| `PUT` | `/notes/{id}` | Update a note | `200` |
| `DELETE` | `/notes/{id}` | Delete a note | `204` |

Requesting a note id that doesn't exist returns `404`. Sending an invalid body returns `422`.

### Search and pagination

`GET /notes` accepts three optional query parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `q` | none | Only return notes whose title or content contains this text (case-insensitive) |
| `limit` | `20` | Maximum number of notes to return (1 to 100) |
| `offset` | `0` | Number of notes to skip |

```bash
curl "http://127.0.0.1:8000/notes?q=milk"             # notes that mention milk
curl "http://127.0.0.1:8000/notes?limit=10&offset=10" # the second page of 10
```

### Example

Request:

```bash
curl -X POST http://127.0.0.1:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "Shopping list", "content": "Milk, eggs, bread"}'
```

Response (`201 Created`):

```json
{
  "id": 1,
  "title": "Shopping list",
  "content": "Milk, eggs, bread",
  "created_at": "2026-12-12T05:55:32Z"
}
```

Sending an empty title returns `422`:

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "title"],
      "msg": "Value error, Title cannot be empty",
      "input": ""
    }
  ]
}
```

## Database schema

```sql
CREATE TABLE notes (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    content    TEXT    NOT NULL DEFAULT '',
    created_at TEXT    NOT NULL
);
```

## Running tests

```bash
pytest
```

```
...........................                        [100%]
27 passed
```

Each test gets its own temporary database, so running the tests never changes your real notes.
