import os
import sqlite3
from flask import g
from werkzeug.security import generate_password_hash

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tracko.db")

def get_db():
    """Returns a SQLite connection with row_factory and foreign keys enabled."""
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def init_db():
    """Creates all tables using CREATE TABLE IF NOT EXISTS."""
    db = get_db()

    # Create users table
    db.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    ''')

    # Create expenses table
    db.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    db.commit()

def seed_db():
    """Inserts sample data for development."""
    db = get_db()

    # Check if we've already seeded
    user = db.execute("SELECT id FROM users WHERE email = ?", ("demo@tracko.com",)).fetchone()
    if user:
        return

    # Insert demo user
    db.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Demo User", "demo@tracko.com", generate_password_hash("demo123"))
    )
    user_id = db.execute("SELECT id FROM users WHERE email = ?", ("demo@tracko.com",)).fetchone()['id']

    # Sample expenses
    expenses = [
        (user_id, 25.50, "Food", "2024-03-01", "Lunch at Cafe"),
        (user_id, 45.00, "Transport", "2024-03-02", "Weekly Commute"),
        (user_id, 120.00, "Bills", "2024-03-05", "Electricity Bill"),
        (user_id, 15.00, "Health", "2024-03-07", "Pharmacy"),
        (user_id, 60.00, "Entertainment", "2024-03-10", "Movie and Snacks"),
        (user_id, 85.00, "Shopping", "2024-03-12", "New Shoes"),
        (user_id, 10.00, "Other", "2024-03-14", "Donation"),
        (user_id, 12.50, "Food", "2024-03-15", "Quick Snack")
    ]

    db.executemany(
        "INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
        expenses
    )
    db.commit()


def create_user(name, email, password):
    """Creates a new user with a hashed password.

    Returns the new user row, or None if the email is already registered.
    """
    db = get_db()
    password_hash = generate_password_hash(password)
    try:
        cursor = db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        return None
    return db.execute(
        "SELECT id, name, email, password_hash, created_at FROM users WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()


def get_user_by_email(email):
    """Returns a user row by email, or None if not found."""
    db = get_db()
    return db.execute(
        "SELECT id, name, email, password_hash, created_at FROM users WHERE email = ?",
        (email.lower(),),
    ).fetchone()


EXPENSE_CATEGORIES = (
    "Food",
    "Transport",
    "Bills",
    "Health",
    "Entertainment",
    "Shopping",
    "Other",
)


def get_user_by_id(user_id):
    """Returns a user row by id, or None if not found."""
    db = get_db()
    return db.execute(
        "SELECT id, name, email, password_hash, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def get_user_expense_summary(user_id, start_date=None, end_date=None):
    """Returns summary stats, recent transactions, and category breakdown for a user."""
    db = get_db()
    where_clause = "WHERE user_id = ?"
    params = [user_id]

    if start_date:
        where_clause += " AND date >= ?"
        params.append(start_date)

    if end_date:
        where_clause += " AND date <= ?"
        params.append(end_date)

    query_params = tuple(params)

    totals = db.execute(
        f"SELECT COUNT(*) AS total_count, COALESCE(SUM(amount), 0) AS total_spent FROM expenses {where_clause}",
        query_params,
    ).fetchone()
    total_count = totals["total_count"]
    total_spent = float(totals["total_spent"] or 0)

    cat_rows = db.execute(
        f"""
        SELECT category, COUNT(*) AS count, COALESCE(SUM(amount), 0) AS total
        FROM expenses
        {where_clause}
        GROUP BY category
        ORDER BY total DESC, category ASC
        """,
        query_params,
    ).fetchall()

    categories = []
    for row in cat_rows:
        cat_total = float(row["total"] or 0)
        percent = (cat_total / total_spent * 100) if total_spent > 0 else 0.0
        categories.append(
            {
                "category": row["category"],
                "count": row["count"],
                "total": cat_total,
                "percent": percent,
            }
        )

    recent_transactions = db.execute(
        f"""
        SELECT id, amount, category, date, description
        FROM expenses
        {where_clause}
        ORDER BY date DESC, id DESC
        LIMIT 5
        """,
        query_params,
    ).fetchall()

    return {
        "total_count": total_count,
        "total_spent": total_spent,
        "top_category": categories[0]["category"] if categories else None,
        "recent_transactions": recent_transactions,
        "categories": categories,
    }


def get_expenses_by_user(user_id, category=None, search=None):
    """Returns all expenses for a user, optionally filtered by category and description."""
    db = get_db()
    query = (
        "SELECT id, user_id, amount, category, date, description, created_at "
        "FROM expenses WHERE user_id = ?"
    )
    params = [user_id]

    if category and category != "All":
        query += " AND category = ?"
        params.append(category)

    if search:
        query += " AND (LOWER(COALESCE(description, '')) LIKE ? OR LOWER(category) LIKE ?)"
        term = f"%{search.lower()}%"
        params.extend([term, term])

    query += " ORDER BY date DESC, id DESC"
    return db.execute(query, params).fetchall()


def get_expense_by_id(expense_id):
    """Returns a single expense row by id, or None if not found."""
    db = get_db()
    return db.execute(
        "SELECT id, user_id, amount, category, date, description, created_at FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()


def create_expense(user_id, amount, category, date, description):
    """Inserts a new expense and returns the created row."""
    db = get_db()
    cursor = db.execute(
        "INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
        (user_id, amount, category, date, description or None),
    )
    db.commit()
    return get_expense_by_id(cursor.lastrowid)


def update_expense(expense_id, amount, category, date, description):
    """Updates an existing expense row."""
    db = get_db()
    db.execute(
        "UPDATE expenses SET amount = ?, category = ?, date = ?, description = ? WHERE id = ?",
        (amount, category, date, description or None, expense_id),
    )
    db.commit()


def delete_expense(expense_id):
    """Deletes an expense row by id."""
    db = get_db()
    db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()


