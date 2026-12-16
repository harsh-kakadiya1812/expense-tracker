import pytest

import database.db as db_module
from app import app
from database.db import create_expense, create_user, init_db


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_tracko.db"
    monkeypatch.setattr(db_module, "DATABASE", str(test_db))
    app.config["TESTING"] = True
    app.secret_key = "test-secret-key"

    with app.test_client() as client:
        with app.app_context():
            init_db()
            user_a = create_user("Alice", "alice@example.com", "Password123")
            user_b = create_user("Bob", "bob@example.com", "Password123")
            client.user_a_id = user_a["id"]
            client.user_b_id = user_b["id"]
        yield client


def _login(client, email, password="Password123"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=False,
    )


def test_expenses_routes_require_login(client):
    assert client.get("/expenses").status_code == 302
    assert client.get("/expenses/add").status_code == 302
    assert client.get("/expenses/1/edit").status_code == 302
    assert client.post("/expenses/1/delete").status_code == 302


def test_add_list_filter_edit_delete_expense(client):
    _login(client, "alice@example.com")

    # Add page renders
    add_page = client.get("/expenses/add")
    assert add_page.status_code == 200
    assert b"Add expense" in add_page.data

    # Create expense
    resp = client.post(
        "/expenses/add",
        data={
            "amount": "245.50",
            "category": "Food",
            "date": "2026-12-16",
            "description": "Filter Coffee",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Filter Coffee" in resp.data
    assert b"245.50" in resp.data

    # Filter by category & search
    filtered_hit = client.get("/expenses?category=Food&q=Coffee")
    assert b"Filter Coffee" in filtered_hit.data

    filtered_miss = client.get("/expenses?category=Bills")
    assert b"Filter Coffee" not in filtered_miss.data
    assert b"No matching expenses" in filtered_miss.data

    # Edit expense
    with app.app_context():
        rows = db_module.get_expenses_by_user(client.user_a_id)
        expense_id = rows[0]["id"]

    edit_page = client.get(f"/expenses/{expense_id}/edit")
    assert edit_page.status_code == 200
    assert b"Filter Coffee" in edit_page.data

    edit_resp = client.post(
        f"/expenses/{expense_id}/edit",
        data={
            "amount": "300.00",
            "category": "Shopping",
            "date": "2026-12-16",
            "description": "Coffee Beans",
        },
        follow_redirects=True,
    )
    assert edit_resp.status_code == 200
    assert b"Coffee Beans" in edit_resp.data
    assert b"300.00" in edit_resp.data

    # Delete expense
    del_resp = client.post(f"/expenses/{expense_id}/delete", follow_redirects=True)
    assert del_resp.status_code == 200
    assert b"Coffee Beans" not in del_resp.data
    assert b"No expenses recorded yet." in del_resp.data


def test_expense_validation_errors(client):
    _login(client, "alice@example.com")

    resp = client.post(
        "/expenses/add",
        data={
            "amount": "-10",
            "category": "Food",
            "date": "2026-12-16",
            "description": "Invalid",
        },
    )
    assert resp.status_code == 200
    assert b"Amount must be greater than zero." in resp.data


def test_expense_ownership_enforced(client):
    with app.app_context():
        bob_expense = create_expense(
            client.user_b_id, 99.0, "Transport", "2026-12-16", "Cab"
        )
        bob_expense_id = bob_expense["id"]

    _login(client, "alice@example.com")

    assert client.get(f"/expenses/{bob_expense_id}/edit").status_code == 403
    assert (
        client.post(
            f"/expenses/{bob_expense_id}/edit",
            data={
                "amount": "10",
                "category": "Food",
                "date": "2026-12-16",
                "description": "Hack",
            },
        ).status_code
        == 403
    )
    assert client.post(f"/expenses/{bob_expense_id}/delete").status_code == 403
    assert client.get("/expenses/99999/edit").status_code == 404
