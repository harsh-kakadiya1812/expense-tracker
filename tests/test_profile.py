import pytest

import database.db as db_module
from app import app
from database.db import create_expense, create_user, init_db


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_profile_tracko.db"
    monkeypatch.setattr(db_module, "DATABASE", str(test_db))
    app.config["TESTING"] = True
    app.secret_key = "test-secret-key"

    with app.test_client() as client:
        with app.app_context():
            init_db()
            user = create_user("Profile User", "profile@example.com", "Password123")
            client.user_id = user["id"]
        yield client


def test_profile_requires_login(client):
    resp = client.get("/profile")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_profile_zero_expenses(client):
    client.post(
        "/login",
        data={"email": "profile@example.com", "password": "Password123"},
    )
    resp = client.get("/profile")
    assert resp.status_code == 200
    assert b"Profile User" in resp.data
    assert b"profile@example.com" in resp.data
    assert b"No expenses recorded yet." in resp.data
    assert b"Add an expense to see your spending breakdown by category." in resp.data


def test_profile_with_expenses(client):
    with app.app_context():
        create_expense(client.user_id, 150.0, "Food", "2026-12-15", "Dinner")
        create_expense(client.user_id, 50.0, "Transport", "2026-12-16", "Metro")

    client.post(
        "/login",
        data={"email": "profile@example.com", "password": "Password123"},
    )
    resp = client.get("/profile")
    assert resp.status_code == 200
    assert b"200.00" in resp.data
    assert b"Dinner" in resp.data
    assert b"Food" in resp.data
    assert b"75.0%" in resp.data
