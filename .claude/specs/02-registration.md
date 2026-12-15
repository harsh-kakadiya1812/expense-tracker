# Spec: Registration

## Overview
This step implements user registration functionality for Tracko. Users can submit a registration form with their name, email, and password. The application validates input, hashes the password using `werkzeug.security`, stores the user in SQLite via `database/db.py`, and logs them in automatically or redirects them to login also shows the succcess message on success.

## Depends on
- `01-database-setup` (users table and database connection helpers).

## Routes
- `POST /register` — Handle user registration form submission — public

## Database changes
No database changes (uses existing `users` table created in Step 1).

## Templates
- **Modify:** `templates/register.html` — Add form action, method="POST", form inputs (`name`, `email`, `password`, `confirm_password`), and flash message support.

## Files to change
- `app.py` — Implement POST handler for `/register` route.
- `templates/register.html` — Update registration form with form fields, CSRF/validation handling, and flash message display.
- `database/db.py` — Add user creation helper function (e.g. `create_user()`) if not already present.

## Files to create
- `tests/test_registration.py` — Unit and integration tests for user registration (duplicate email handling, successful registration, password hashing).

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`

## Definition of done
1. Registering with valid details creates a new user record in the database with a hashed password and redirects appropriately.
2. Registering with an existing email shows an error message.
3. Password confirmation validation ensures passwords match before registration.
4. Unit tests in `tests/test_registration.py` pass successfully via pytest.
