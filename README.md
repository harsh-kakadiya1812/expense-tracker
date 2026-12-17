# Tracko — Expense Tracker

Tracko is a full-stack personal expense tracker web application built with **Flask**, **SQLite**, and **vanilla HTML/CSS/JavaScript**. It lets users register, sign in, log and manage daily expenses, filter spending by category or search query, and review date-filtered expense summaries on their profile page.

**Live Demo:** [https://expense-tracker-production-1243e929.up.railway.app](https://expense-tracker-production-1243e929.up.railway.app)

---

## Features

- **User Authentication & Sessions**
  - Register with name, email, and password confirmation.
  - Secure password hashing and verification via `werkzeug.security`.
  - Cookie-based Flask sessions with login-required guards on protected routes.
- **Expense Management (CRUD)**
  - Add, view, edit, and delete expenses with validation for positive amounts, valid categories, `YYYY-MM-DD` dates, and descriptions (up to 120 characters).
  - Strict ownership checks (`403 Forbidden` / `404 Not Found`) so users can only modify or delete their own expenses.
- **Search & Filtering**
  - Filter expenses by category or search text (`?category=...&q=...`) with live filtered totals.
  - Filter profile spending summaries by custom date ranges (`?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD`).
- **Automatic Database Setup & Seeding**
  - Initializes SQLite tables (`users`, `expenses`) automatically on startup and seeds a demo account for quick testing.

---

## Tech Stack

- **Backend:** Python, Flask `3.1.3`, Werkzeug `3.1.6`
- **Database:** SQLite3 (with `PRAGMA foreign_keys = ON`)
- **Frontend:** Jinja2 templates, vanilla CSS (`static/css/style.css`), vanilla JS (`static/js/main.js`)
- **Production Server:** Gunicorn `23.0.0`
- **Testing:** `pytest` `8.3.5`, `pytest-flask` `1.3.0`

---

## Project Structure

```text
expense-tracker/
├── app.py                     # Flask application and all route handlers
├── Procfile                   # Production startup command for Railway/Gunicorn
├── pytest.ini                 # Pytest configuration (pythonpath = .)
├── requirements.txt           # Python dependencies
├── database/
│   └── db.py                  # SQLite connection, schema init, seeding, and query helpers
├── static/
│   ├── css/
│   │   └── style.css          # Application styles
│   └── js/
│       └── main.js            # Client-side JavaScript
├── templates/
│   ├── base.html              # Shared base layout
│   ├── landing.html           # Home / landing page
│   ├── register.html          # User registration page
│   ├── login.html             # User sign-in page
│   ├── profile.html           # User profile & date-filtered spending summary
│   ├── expenses.html          # Expense list, category filter, and search
│   ├── add_expense.html       # Add expense page
│   ├── edit_expense.html      # Edit expense page
│   ├── _expense_form.html     # Shared expense form partial
│   ├── terms.html             # Terms & Conditions page
│   └── privacy.html           # Privacy Policy page
└── tests/
    ├── test_registration.py
    ├── test_login.py
    ├── test_profile.py
    └── test_expenses.py
```

---

## Getting Started (Local Development)

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd expense-tracker
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the development server

```bash
python app.py
```

The app starts on **`http://127.0.0.1:5001`**.

### Demo Account

On first startup, `seed_db()` creates a demo user automatically:

- **Email:** `demo@tracko.com`
- **Password:** `demo123`

---

## Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `SECRET_KEY` | Flask session signing key | `dev-secret-key-change-in-production` |
| `PORT` | Port used by Gunicorn in production | Set automatically by Railway |

> **Note:** Always set a strong `SECRET_KEY` in production environments.

---

## Routes Overview

| Route | Methods | Auth Required | Description |
| --- | --- | --- | --- |
| `/` | `GET` | No | Landing page |
| `/register` | `GET`, `POST` | No | Create a new user account |
| `/login` | `GET`, `POST` | No | Sign in to an existing account |
| `/logout` | `GET` | No | Clear session and sign out |
| `/profile` | `GET` | Yes | Profile overview & date-filtered expense summary |
| `/expenses` | `GET` | Yes | List, filter, and search expenses |
| `/expenses/add` | `GET`, `POST` | Yes | Add a new expense |
| `/expenses/<id>/edit` | `GET`, `POST` | Yes | Edit an existing expense (owner only) |
| `/expenses/<id>/delete` | `POST` | Yes | Delete an expense (owner only) |
| `/terms` | `GET` | No | Terms & Conditions |
| `/privacy` | `GET` | No | Privacy Policy |

---

## Database Schema

Tracko uses SQLite (`database/tracko.db`) with foreign key constraints enabled on every connection (`PRAGMA foreign_keys = ON`):

- **`users`**: `id`, `name`, `email` (unique), `password_hash`, `created_at`
- **`expenses`**: `id`, `user_id` (FK → `users.id`), `amount`, `category`, `date`, `description`, `created_at`

---

## Running Tests

Run the full `pytest` suite from the project root:

```bash
pytest
```

Run a specific test file or test case:

```bash
pytest tests/test_expenses.py
pytest -k "test_name"
```

---

## Deployment (Railway)

This repository includes a `Procfile` configured for Railway:

```text
web: gunicorn app:app --bind 0.0.0.0:$PORT
```

To deploy using the Railway CLI:

```bash
railway login
railway up
railway domain
```

> **Production Tip:** Set `SECRET_KEY` in your Railway service variables, and attach a Railway Volume (or migrate to PostgreSQL) if you want SQLite data to persist across redeployments.
