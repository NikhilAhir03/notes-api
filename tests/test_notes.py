"""At least one test per endpoint, plus the error cases."""


# ---------- POST /notes ----------

def test_create_note(client):
    response = client.post("/notes", json={"title": "Groceries", "content": "Milk"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Groceries"
    assert data["content"] == "Milk"
    assert "created_at" in data


def test_create_note_without_content(client):
    response = client.post("/notes", json={"title": "Just a title"})
    assert response.status_code == 201
    assert response.json()["content"] == ""


def test_create_note_strips_title_spaces(client):
    response = client.post("/notes", json={"title": "  Trimmed  "})
    assert response.json()["title"] == "Trimmed"


def test_create_note_rejects_empty_title(client):
    response = client.post("/notes", json={"title": ""})
    assert response.status_code == 422
    assert "Title cannot be empty" in response.text


def test_create_note_rejects_blank_title(client):
    response = client.post("/notes", json={"title": "    "})
    assert response.status_code == 422


def test_create_note_rejects_missing_title(client):
    response = client.post("/notes", json={"content": "No title here"})
    assert response.status_code == 422


# ---------- GET /notes ----------

def test_list_notes_empty(client):
    response = client.get("/notes")
    assert response.status_code == 200
    assert response.json() == []


def test_list_notes(client):
    client.post("/notes", json={"title": "One"})
    client.post("/notes", json={"title": "Two"})
    response = client.get("/notes")
    assert response.status_code == 200
    assert [n["title"] for n in response.json()] == ["One", "Two"]


# ---------- GET /notes/{id} ----------

def test_get_note(client, note):
    response = client.get(f"/notes/{note['id']}")
    assert response.status_code == 200
    assert response.json() == note


def test_get_missing_note(client):
    response = client.get("/notes/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Note 999 not found"


# ---------- PUT /notes/{id} ----------

def test_update_note(client, note):
    response = client.put(
        f"/notes/{note['id']}", json={"title": "Updated", "content": "New text"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated"
    assert data["content"] == "New text"
    assert data["created_at"] == note["created_at"]  # creation time doesn't change


def test_update_missing_note(client):
    response = client.put("/notes/999", json={"title": "Nope"})
    assert response.status_code == 404


def test_update_note_rejects_empty_title(client, note):
    response = client.put(f"/notes/{note['id']}", json={"title": ""})
    assert response.status_code == 422


# ---------- DELETE /notes/{id} ----------

def test_delete_note(client, note):
    response = client.delete(f"/notes/{note['id']}")
    assert response.status_code == 204
    assert client.get(f"/notes/{note['id']}").status_code == 404


def test_delete_missing_note(client):
    response = client.delete("/notes/999")
    assert response.status_code == 404
