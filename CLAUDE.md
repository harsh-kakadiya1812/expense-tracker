# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Description

Tracko is an educational expense tracker web application built with Flask. It is developed incrementally, guiding students through building a CRUD app with user authentication and SQLite persistence.

## Architecture & Structure

```
expense-tracker/
├── app.py              # All routes — single file, no blueprints
├── database/
│   └── db.py           # SQLite helpers: get_db(), init_db(), seed_db()
├── templates/
│   ├── base.html       # Shared layout — all templates must extend this
│   └── *.html          # One template per page
├── static/
│   ├── css/
│   │   └── style.css   # Global & page styles
│   └── js/
│       └── main.js     # Vanilla JS only
└── requirements.txt
```

**Where things belong:**
- New routes → `app.py` only (no blueprints)
- DB logic → `database/db.py` only (never inline in routes)
- New pages → new `.html` file extending `base.html`
- Page-specific styles → `static/css/style.css` or a new `.css` file (no inline `<style>` tags)

### Route Status
- **Implemented:** `/`, `/register`, `/login`, `/terms`, `/privacy`.
- **Stubs:** `/logout`, `/profile`, and expense CRUD routes (`/expenses/*`) are placeholders to be implemented in upcoming steps.
- **Tests:** `tests/` does not exist yet; create it when adding `pytest` / `pytest-flask` tests.

## Commands
```powershell
# Setup
python -m venv venv
.\venv\Scripts\Activate.ps1        
pip install -r requirements.txt

# Run dev server (port 5001)
.\venv\Scripts\python.exe app.py

# Run tests (once tests/ is created)
.\venv\Scripts\pytest.exe
.\venv\Scripts\pytest.exe tests\test_foo.py
.\venv\Scripts\pytest.exe -k "test_name"
.\venv\Scripts\pytest.exe -s
```

## Code Style & Guidelines

- **Flask Idioms:** Use explicit `render_template()` / `url_for()` calls and `abort()` for HTTP errors (never bare `"error string"` returns).
- **Slim Routes:** Keep route functions single-responsibility — validate input, call `database/db.py` helpers, render template or redirect.
- **Naming:** Follow Python PEP 8 conventions.
- **SQL Safety:** Always use parameterized queries (`?` placeholders) — never f-strings in SQL.

## Auth & Security

- **Passwords:** Hash and verify passwords with `werkzeug.security` (`generate_password_hash` / `check_password_hash`).
- **Sessions:** Track logged-in state with Flask `session`; configure `app.secret_key` from `os.environ.get("SECRET_KEY")` with a local dev fallback.
- **Ownership Checks:** `/expenses/<id>/edit` and `/expenses/<id>/delete` must verify the expense belongs to the currently logged-in user before modifying or deleting it.

## Warnings & Constraints

- **Do NOT commit credentials:** Never commit secrets, `.env` files, or API keys.
- **Avoid Over-Engineering:** Keep implementations simple and aligned with the step-by-step structure.
- **Never hardcode URLs** in templates — always use `url_for()`.
- **Never install new packages** without flagging it — keep `requirements.txt` in sync.
- **Never use JS frameworks** — the frontend is intentionally vanilla HTML/CSS/JS.
- **`database/db.py` is currently a stub** — do not assume helpers exist until Step 1 is implemented.
- **SQLite foreign keys:** Off by default; `get_db()` must run `PRAGMA foreign_keys = ON` on every connection.
- **Port:** The app runs on **port 5001** (not 5000) — do not change this.

## Subagent Policy

- **Explore:** Use a builtin Explore subagent for broad multi-file searches or when entering Plan Mode; read known files directly.
- **Testing & Verification:** Run `pytest` directly for quick checks; use a subagent for larger multi-file reviews or noisy test runs.
- **Scope & Review:** Give subagents a clear scope and review their output before committing or finalizing.
