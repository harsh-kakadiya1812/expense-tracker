import pytest
from app import app
from database.db import get_db, init_db

@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.secret_key = "test-secret-key"
    with app.test_client() as client:
        with app.app_context():
            init_db()
            # Register a user
            from database.db import create_user
            create_user("Test User", "test@example.com", "Password123")
        yield client

def test_login_success(client):
    response = client.post("/login", data={"email": "test@example.com", "password": "Password123"}, follow_redirects=True)
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get("user_id") is not None

def test_login_failure(client):
    response = client.post("/login", data={"email": "test@example.com", "password": "WrongPassword"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid credentials" in response.data
    with client.session_transaction() as sess:
        assert sess.get("user_id") is None

def test_logout(client):
    client.post("/login", data={"email": "test@example.com", "password": "Password123"})
    response = client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get("user_id") is None
