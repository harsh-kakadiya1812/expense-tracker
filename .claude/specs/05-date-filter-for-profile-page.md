# Spec: Date Filter for Profile Page

## Overview
This feature adds a date range filtering capability to the user's profile page and expense summaries. Students will learn how to accept `start_date` and `end_date` query parameters, validate ISO date strings (`YYYY-MM-DD`), update SQLite queries with optional date range clauses, and preserve the active filter values in the form inputs in Tracko.

## Depends on
- `04-profile-page-design` (profile page route, `templates/profile.html`, and `get_user_expense_summary()`)

## Routes
- `GET /profile` — View profile with optional `start_date` and `end_date` query parameters — logged-in users only (redirects to `/login` if unauthenticated)

## Database changes
No database changes. Uses existing `expenses` table columns (`date`).

## Templates
- **Create:** No new templates.
- **Modify:**
  - `templates/profile.html` — Add a `GET` date filter form (`start_date`, `end_date`, submit button, and reset link via `url_for('profile')`), preserving submitted filter values in the inputs and reflecting the filtered summary and recent transactions.

## Files to change
- `app.py` — Update `profile()` to read and validate `start_date` and `end_date` query parameters (`YYYY-MM-DD`), flash an error on invalid or inverted ranges (`start_date > end_date`), and pass filter values to `get_user_expense_summary()` and `profile.html`.
- `database/db.py` — Update `get_user_expense_summary(user_id, start_date=None, end_date=None)` to filter totals, category breakdown, and recent transactions by inclusive `date` bounds when `start_date` and/or `end_date` are provided.
- `templates/profile.html` — Add the date filter form and reset control using `url_for('profile')`.
- `static/css/style.css` — Add styling for the date filter form and controls using CSS variables only.
- `tests/test_profile.py` — Add tests for inclusive date range filtering, single-bound filtering (`start_date` only / `end_date` only), invalid date format, inverted range, and empty filtered results.

## Files to create
No new files.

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
1. Visiting `/profile?start_date=2024-03-01&end_date=2024-03-10` filters total expense count, total spent, top category, category breakdown, and recent transactions to only include expenses within that inclusive date range, and retains the filter values in the form inputs.
2. Filtering with only `start_date` or only `end_date` applies a single-sided inclusive bound, and the reset control clears the filter back to `/profile`.
3. Invalid date formats or inverted ranges (`start_date > end_date`) flash a friendly error message and fall back safely without crashing.
4. Styles live in `static/css/style.css` using CSS variables with no inline `<style>` tags, and template links/form actions use `url_for()`.
5. Tests in `tests/test_profile.py` cover date filtering and edge cases, and pass via `pytest`.
