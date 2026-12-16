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


def _login_profile_user(client):
    client.post(
        "/login",
        data={"email": "profile@example.com", "password": "Password123"},
    )


def test_profile_date_filter_inclusive_range(client):
    with app.app_context():
        create_expense(client.user_id, 25.50, "Food", "2024-03-01", "Cafe Lunch")
        create_expense(client.user_id, 60.00, "Entertainment", "2024-03-10", "Movie Night")
        create_expense(client.user_id, 100.00, "Shopping", "2024-03-15", "New Shoes")

    _login_profile_user(client)
    resp = client.get("/profile?start_date=2024-03-01&end_date=2024-03-10")
    assert resp.status_code == 200
    assert b"85.50" in resp.data
    assert b"Cafe Lunch" in resp.data
    assert b"Movie Night" in resp.data
    assert b"New Shoes" not in resp.data
    assert b'value="2024-03-01"' in resp.data
    assert b'value="2024-03-10"' in resp.data
    assert b"Reset" in resp.data


def test_profile_date_filter_single_bounds(client):
    with app.app_context():
        create_expense(client.user_id, 20.00, "Food", "2024-03-01", "Early Meal")
        create_expense(client.user_id, 50.00, "Bills", "2024-03-10", "Mid Bill")
        create_expense(client.user_id, 80.00, "Shopping", "2024-03-20", "Late Buy")

    _login_profile_user(client)

    resp_start = client.get("/profile?start_date=2024-03-10")
    assert resp_start.status_code == 200
    assert b"130.00" in resp_start.data
    assert b"Early Meal" not in resp_start.data
    assert b"Mid Bill" in resp_start.data
    assert b"Late Buy" in resp_start.data

    resp_end = client.get("/profile?end_date=2024-03-10")
    assert resp_end.status_code == 200
    assert b"70.00" in resp_end.data
    assert b"Early Meal" in resp_end.data
    assert b"Mid Bill" in resp_end.data
    assert b"Late Buy" not in resp_end.data


def test_profile_date_filter_empty_range(client):
    with app.app_context():
        create_expense(client.user_id, 40.00, "Food", "2024-03-05", "Lunch")

    _login_profile_user(client)
    resp = client.get("/profile?start_date=2024-04-01&end_date=2024-04-10")
    assert resp.status_code == 200
    assert b"0.00" in resp.data
    assert b"No expenses found for the selected date range." in resp.data


def test_profile_date_filter_invalid_format(client):
    with app.app_context():
        create_expense(client.user_id, 40.00, "Food", "2024-03-05", "Lunch")

    _login_profile_user(client)
    resp = client.get("/profile?start_date=not-a-date&end_date=2024-03-10")
    assert resp.status_code == 200
    assert b"Please enter valid dates in YYYY-MM-DD format." in resp.data
    assert b"40.00" in resp.data
    assert b"Lunch" in resp.data


def test_profile_date_filter_inverted_range(client):
    with app.app_context():
        create_expense(client.user_id, 40.00, "Food", "2024-03-05", "Lunch")

    _login_profile_user(client)
    resp = client.get("/profile?start_date=2024-03-20&end_date=2024-03-01")
    assert resp.status_code == 200
    assert b"Start date cannot be after end date." in resp.data
    assert b"40.00" in resp.data
    assert b"Lunch" in resp.data


def test_home_hero_buttons_visibility(client):
    logged_out_resp = client.get("/")
    assert logged_out_resp.status_code == 200
    assert b'href="/register" class="hero-btn"' in logged_out_resp.data
    assert b'href="/expenses/add" class="hero-btn"' not in logged_out_resp.data
    assert b'href="/profile" class="hero-btn"' not in logged_out_resp.data

    _login_profile_user(client)
    logged_in_resp = client.get("/")
    assert logged_in_resp.status_code == 200
    assert b'href="/expenses/add" class="hero-btn"' in logged_in_resp.data
    assert b'href="/profile" class="hero-btn"' in logged_in_resp.data
    assert b'href="/register" class="hero-btn"' not in logged_in_resp.data
