# Spec: Profile Page Design

## Overview
This step implements the Profile page (`/profile`) for authenticated users in the Tracko expense tracker. The profile page allows users to view their account information (name, email, member since date) and view statistics/summaries regarding their expenses (total expenses count, total amount spent, and breakdown by category) in a clean, responsive layout consistent with the Tracko application design.

## Depends on
- `01-database-setup` (`users` and `expenses` tables, `get_db()`)
- `02-registration` (user creation)
- `03-login` (session-based authentication)

## Routes
- `GET /profile` — Displays the user's profile information and expense summary statistics — logged-in users only (redirects to `/login` if unauthenticated)

## Database changes
No database changes required. Uses existing `users` and `expenses` tables via helper functions in `database/db.py`.

## Templates
- **Create:** `templates/profile.html` — Displays user account details, summary stat cards (total expenses, total spent), and category breakdown, extending `base.html`.
- **Modify:** `templates/base.html` — Add a navigation link to `url_for('profile')` in the navbar when `session.get("user_id")` is set.

## Files to change
- `app.py` — Replace the `/profile` stub with auth check (`session.get("user_id")`), stale-session fallback (clear session and redirect to `login` if user not found), and calls to `get_user_by_id()` and `get_user_expense_summary()`.
- `database/db.py` — Add `get_user_by_id(user_id)` and `get_user_expense_summary(user_id)` (using `COALESCE(SUM(amount), 0)` for total spent, expense count, and per-category totals).
- `templates/base.html` — Add navigation link to Profile using `url_for('profile')` for logged-in users.
- `static/css/style.css` — Add styling for the profile page layout, cards, and summary stats using CSS variables only.

## Files to create
- `templates/profile.html`
- `tests/test_profile.py` — Tests for logged-out redirect to `/login`, logged-in profile rendering with user info and expense stats, and zero-expense edge case.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only (`?` placeholders)
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Never hardcode URLs in templates — always use `url_for()`
- No inline `<style>` tags — put styles in `static/css/style.css`

## Definition of done
1. Visiting `/profile` while logged out redirects to `/login`.
2. Visiting `/profile` while logged in displays the correct user name, email, account creation date, total expense count, total amount spent, and category breakdown (handling 0 expenses gracefully).
3. The navigation bar links to Profile via `url_for('profile')` when a user is authenticated.
4. The page uses CSS variables in `static/css/style.css` with no inline `<style>` tags.
5. Unit tests in `tests/test_profile.py` pass via `pytest`.
