import pytest

from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    import database.db as db_module

    monkeypatch.setattr(db_module, "DATABASE", str(tmp_path / "test_tracko.db"))
    app.config["TESTING"] = True
    app.secret_key = "test-secret-key"
    with app.test_client() as client:
        with app.app_context():
            db_module.init_db()
        yield client


def test_register_success(client):
    """Registering with valid details creates a user with a hashed password and redirects."""
    response = client.post(
        "/register",
        data={
            "name": "Nitish Kumar",
            "email": "nitish@example.com",
            "password": "StrongPass123",
            "confirm_password": "StrongPass123",
        },
        follow_redirects=False,
    )
    assert response.status_code == 302

    from database.db import get_db

    with app.app_context():
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", ("nitish@example.com",)
        ).fetchone()
    assert user is not None
    assert user["name"] == "Nitish Kumar"
    assert user["password_hash"] != "StrongPass123"


def test_register_duplicate_email(client):
    """Registering with an existing email shows an error and does not create a duplicate."""
    client.post(
        "/register",
        data={
            "name": "First User",
            "email": "dup@example.com",
            "password": "Pass1234",
            "confirm_password": "Pass1234",
        },
    )
    response = client.post(
        "/register",
        data={
            "name": "Second User",
            "email": "dup@example.com",
            "password": "Pass1234",
            "confirm_password": "Pass1234",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"already registered" in response.data

    from database.db import get_db

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) AS c FROM users WHERE email = ?", ("dup@example.com",)
        ).fetchone()["c"]
    assert count == 1


def test_register_password_mismatch(client):
    """Password confirmation validation ensures passwords match before registration."""
    response = client.post(
        "/register",
        data={
            "name": "Mismatch User",
            "email": "mismatch@example.com",
            "password": "Pass1234",
            "confirm_password": "DifferentPass",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"do not match" in response.data

    from database.db import get_db

    with app.app_context():
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", ("mismatch@example.com",)
        ).fetchone()
    assert user is None


def test_register_missing_fields(client):
    """All fields are required; empty submission shows an error and creates no user."""
    response = client.post(
        "/register",
        data={
            "name": "",
            "email": "",
            "password": "",
            "confirm_password": "",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"required" in response.data.lower()

    from database.db import get_db

    with app.app_context():
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", ("",)
        ).fetchone()
    assert user is None
