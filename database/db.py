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


