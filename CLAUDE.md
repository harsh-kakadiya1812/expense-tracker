# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Description

This is an educational expense tracker web application built using the Flask framework. It is designed to be developed incrementally, guiding students through the process of building a functional CRUD application with user authentication and database persistence.

## Architecture & Structure

```
Tracko/
├── app.py              # All routes — single file, no blueprints
├── database/
│   └── db.py           # SQLite helpers: get_db(), init_db(), seed_db()
├── templates/
│   ├── base.html       # Shared layout — all templates must extend this
│   └── *.html          # One template per page
├── static/
│   ├── css/
│   │   ├── style.css       # Global styles
│   │   └── landing.css     # Landing-page-only styles
│   └── js/
│       └── main.js         # Vanilla JS only
└── requirements.txt
```
**Where things belong:**
- New routes → `app.py` only, no blueprints
- DB logic → `database/db.py` only, never inline in routes
- New pages → new `.html` file extending `base.html`
- Page-specific styles → new `.css` file, not inline `<style>` tags

### Route Status
- **Implemented:** Core landing, auth-related templates (`/`, `/register`, `/login`, `/terms`, `/privacy`).
- **Stubs:** Functional routes like `/logout`, `/profile`, and expense CRUD operations (`/expenses/*`) are currently placeholders and require implementation.

## Commands
```bash
# Setup
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run dev server (port 5001)
python app.py

# Run all tests
pytest

# Run a specific test file
pytest tests/test_foo.py

# Run a specific test by name
pytest -k "test_name"

# Run tests with output visible
pytest -s
```

## Code Style & Guidelines

- **Flask Idioms:** Use standard Flask patterns (blueprints if the app grows, explicit template rendering).
- **Conciseness:** Keep route logic slim; delegate business logic to services or database modules.
- **Naming:** Follow Python PEP 8 conventions.
- Error handling: use `abort()` for HTTP errors, not bare `return "error string"`
- Route functions: one responsibility only — fetch data, render template, done
- DB queries: always use parameterized queries (`?` placeholders) — never f-strings in SQL


## Warnings & Constraints

- **Do NOT commit credentials:** Ensure no secrets or API keys are ever committed to the repository.
- **Avoid Over-Engineering:** Keep the implementation simple; follow the project's step-by-step evolution (e.g., placeholder implementations).
- **Environment:** Be mindful of the local environment settings in `venv/`.
- **Never use raw string returns for stub routes** once a step is implemented — always render a template
- **Never hardcode URLs** in templates — always use `url_for()`
- **Never put DB logic in route functions** — it belongs in `database/db.py`
- **Never install new packages** mid-feature without flagging it — keep `requirements.txt` in sync
- **Never use JS frameworks** — the frontend is intentionally vanilla
- **`database/db.py` is currently empty** — do not assume helpers exist until the step that implements them
- **FK enforcement is manual** — SQLite foreign keys are off by default; `get_db()` must run `PRAGMA foreign_keys = ON` on every connection
- The app runs on **port 5001**, not the Flask default 5000 — don't change this

## Subagent Policy

- **Autonomy:** Use subagents for independent tasks (e.g., refactoring specific modules, researching library usage) but maintain overall control.
- **Scope:** Clearly define the task scope when spawning a subagent to prevent drift.
- **Verification:** Always review subagent outputs before committing changes or finalizing tasks.
- Always use a builtin explore subagent for codebase exploration 
  before implementing any new feature
- Always use a subagent to verify test results 
  after any implementation
- When asked to plan, delegate codebase research 
  to a subagent before presenting the plan
- always use a builtin plan subagent in plan mode
