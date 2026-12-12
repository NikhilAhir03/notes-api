import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A test client that uses a fresh, empty database for every test."""
    monkeypatch.setenv("NOTES_DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as test_client:  # "with" runs the startup code (creates the table)
        yield test_client


@pytest.fixture
def note(client):
    """A note that already exists, for tests that need one."""
    response = client.post("/notes", json={"title": "First note", "content": "Hello"})
    return response.json()
