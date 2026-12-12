"""Notes API: create, read, update and delete notes."""

import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status

from app.database import get_db, init_db
from app.schemas import NoteIn, NoteOut


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # runs once when the server starts
    yield


app = FastAPI(
    title="Notes API",
    description="A simple REST API for notes, built with FastAPI and SQLite.",
    version="1.0.0",
    lifespan=lifespan,
)


def fetch_note(db: sqlite3.Connection, note_id: int) -> sqlite3.Row:
    """Return one note, or raise a 404 error if it doesn't exist."""
    row = db.execute(
        "SELECT id, title, content, created_at FROM notes WHERE id = ?",
        (note_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Note {note_id} not found")
    return row


@app.get("/", tags=["health"])
def health() -> dict:
    return {"status": "ok"}


@app.post("/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED, tags=["notes"])
def create_note(note: NoteIn, db: sqlite3.Connection = Depends(get_db)):
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cursor = db.execute(
        "INSERT INTO notes (title, content, created_at) VALUES (?, ?, ?)",
        (note.title, note.content, created_at),
    )
    db.commit()
    return dict(fetch_note(db, cursor.lastrowid))


def escape_like(text: str) -> str:
    """Make % and _ in a search term match literally instead of acting as wildcards."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@app.get("/notes", response_model=list[NoteOut], tags=["notes"])
def list_notes(
    q: str | None = Query(
        default=None,
        max_length=100,
        description="Only return notes whose title or content contains this text",
    ),
    limit: int = Query(default=20, ge=1, le=100, description="Maximum number of notes to return"),
    offset: int = Query(default=0, ge=0, description="Number of notes to skip"),
    db: sqlite3.Connection = Depends(get_db),
):
    sql = "SELECT id, title, content, created_at FROM notes"
    params: list = []
    if q:
        sql += " WHERE title LIKE ? ESCAPE '\\' OR content LIKE ? ESCAPE '\\'"
        pattern = f"%{escape_like(q)}%"
        params += [pattern, pattern]
    sql += " ORDER BY id LIMIT ? OFFSET ?"
    params += [limit, offset]
    rows = db.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


@app.get("/notes/{note_id}", response_model=NoteOut, tags=["notes"])
def get_note(note_id: int, db: sqlite3.Connection = Depends(get_db)):
    return dict(fetch_note(db, note_id))


@app.put("/notes/{note_id}", response_model=NoteOut, tags=["notes"])
def update_note(note_id: int, note: NoteIn, db: sqlite3.Connection = Depends(get_db)):
    fetch_note(db, note_id)  # 404 if it doesn't exist
    db.execute(
        "UPDATE notes SET title = ?, content = ? WHERE id = ?",
        (note.title, note.content, note_id),
    )
    db.commit()
    return dict(fetch_note(db, note_id))


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["notes"])
def delete_note(note_id: int, db: sqlite3.Connection = Depends(get_db)):
    fetch_note(db, note_id)  # 404 if it doesn't exist
    db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
