# Spec: Login

## Overview
This step implements user authentication (login and logout) for Tracko. It allows registered users to securely access their accounts by verifying their credentials against the stored password hashes. Logout functionality clears the user session, ensuring shared device security.

## Depends on
- `01-database-setup` (users table)
- `02-registration` (user creation and password hashing)

## Routes
- `POST /login` — Handle login form submission — public
- `GET /logout` — Clear session and redirect to landing — logged-in

## Database changes
No database changes.

## Templates
- **Modify:** `templates/login.html` — Update form action to `url_for('login')`, method="POST", add flash message support.
- **Modify:** `templates/base.html` — Conditionally show "Sign in" / "Get started" or "Logout" based on `session.user_id`.

## Files to change
- `app.py` — Implement POST handler for `/login` and GET handler for `/logout`.
- `database/db.py` — Add `get_user_by_email(email)` helper.
- `templates/login.html` — Form updates and flash messages.
- `templates/base.html` — Navigation updates.

## Files to create
- `tests/test_login.py` — Tests for successful login, invalid credentials, and logout.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords verified with `werkzeug.security.check_password_hash`
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`

## Definition of done
1. Logging in with valid credentials creates a session and redirects to landing (or dashboard in future).
2. Logging in with invalid email or password shows a generic "Invalid credentials" error.
3. Logout clears the session and redirects to landing.
4. Navigation bar correctly toggles between Login/Register and Logout links.
5. Unit tests in `tests/test_login.py` pass.
