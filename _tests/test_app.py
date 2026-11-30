from webtest import TestApp
import pytest
import z_database
import app


@pytest.fixture
def client(tmp_path):
    # Fresh empty database for every test
    _app = app.create_app(str(tmp_path / "test.db"))
    return TestApp(_app)

def test_list_users_empty(client):
    res = client.get("/users")
    assert res.status_code == 200
    assert res.json == {"users": []}

def test_create_and_get_user(client):
    res = client.post_json("/users", {"name": "Ana", "email": "ana@example.com"})
    assert res.status_code == 201
    user_id = res.json["id"]

    res = client.get(f"/users/{user_id}")
    assert res.json["name"] == "Ana"
    assert res.json["email"] == "ana@example.com"

def test_missing_fields_returns_400(client):
    res = client.post_json("/users", {"name": "Ana"}, status=400)
    assert "error" in res.json

def test_duplicate_email_returns_409(client):
    payload = {"name": "Ana", "email": "ana@example.com"}
    client.post_json("/users", payload)
    client.post_json("/users", payload, status=409)

def test_unknown_user_returns_404(client):
    client.get("/users/999", status=404)