"""Tests for search and pagination on GET /notes."""

import pytest


@pytest.fixture
def notes(client):
    """Five notes to search and page through."""
    data = [
        ("Shopping list", "Milk, eggs, bread"),
        ("Recipe", "Add milk to the flour"),
        ("Gym", "Leg day on Monday"),
        ("Budget", "Save 20% this month"),
        ("File names", "Use snake_case"),
    ]
    for title, content in data:
        client.post("/notes", json={"title": title, "content": content})


# ---------- search: GET /notes?q= ----------

def test_search_matches_title(client, notes):
    response = client.get("/notes", params={"q": "gym"})
    assert response.status_code == 200
    assert [n["title"] for n in response.json()] == ["Gym"]


def test_search_matches_content(client, notes):
    response = client.get("/notes", params={"q": "monday"})
    assert [n["title"] for n in response.json()] == ["Gym"]


def test_search_is_case_insensitive(client, notes):
    response = client.get("/notes", params={"q": "MILK"})
    assert [n["title"] for n in response.json()] == ["Shopping list", "Recipe"]


def test_search_with_no_matches(client, notes):
    response = client.get("/notes", params={"q": "pizza"})
    assert response.status_code == 200
    assert response.json() == []


def test_search_treats_percent_and_underscore_as_plain_text(client, notes):
    assert [n["title"] for n in client.get("/notes", params={"q": "%"}).json()] == ["Budget"]
    assert [n["title"] for n in client.get("/notes", params={"q": "_"}).json()] == ["File names"]


# ---------- pagination: GET /notes?limit=&offset= ----------

def test_limit(client, notes):
    response = client.get("/notes", params={"limit": 2})
    assert [n["id"] for n in response.json()] == [1, 2]


def test_limit_and_offset(client, notes):
    response = client.get("/notes", params={"limit": 2, "offset": 2})
    assert [n["id"] for n in response.json()] == [3, 4]


def test_offset_past_the_end(client, notes):
    response = client.get("/notes", params={"offset": 50})
    assert response.json() == []


def test_search_and_pagination_together(client, notes):
    response = client.get("/notes", params={"q": "milk", "limit": 1, "offset": 1})
    assert [n["title"] for n in response.json()] == ["Recipe"]


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"offset": -1}])
def test_invalid_pagination_values(client, params):
    response = client.get("/notes", params=params)
    assert response.status_code == 422
