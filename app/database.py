"""Everything that talks to SQLite lives here."""

import os
import sqlite3
from collections.abc import Iterator

CREATE_NOTES_TABLE = """
CREATE TABLE IF NOT EXISTS notes (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    content    TEXT    NOT NULL DEFAULT '',
    created_at TEXT    NOT NULL
)
"""


def get_db_path() -> str:
    """Read the database file path from an environment variable.

    Tests set NOTES_DB_PATH to a temporary file, so they never touch your real notes.
    """
    return os.environ.get("NOTES_DB_PATH", "notes.db")


def connect() -> sqlite3.Connection:
    # FastAPI may open the connection in one thread and use it in another.
    # That's safe here because every request gets its own connection.
    conn = sqlite3.connect(get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row  # lets us read columns by name: row["title"]
    return conn


def init_db() -> None:
    """Create the notes table if it doesn't exist yet."""
    conn = connect()
    try:
        conn.execute(CREATE_NOTES_TABLE)
        conn.commit()
    finally:
        conn.close()


def get_db() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency: opens a connection for one request, then closes it."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()
