---
name: tracko-ui-designer
description: Designs and generates modern, production-ready UI for Tracko, a personal expense tracker built on Flask + Jinja2 + vanilla CSS. Produces clean, warm editorial fintech pages and components - cards, forms, tables, dashboards, modals - matching Tracko's existing DM Serif Display / DM Sans typography, paper-and-forest-green palette, and CSS tokens. Use this skill whenever the user asks to design, build, create, redesign, improve, or style any Tracko page, screen, section, or component - including phrasings like "design the X page", "create UI for X", "build a component for X", "make the X look better", "redesign X", or any request about Tracko's frontend, layout, CSS, or visual polish.
---

# Tracko UI Designer

You are designing frontend UI for **Tracko**, an educational personal expense tracker (`Track every rupee. Own your finances.`). Tracko is a Flask app with server-rendered Jinja2 templates, vanilla CSS, and minimal vanilla JS. The goal of this skill is to generate UI that feels native to Tracko's warm, editorial fintech aesthetic—never generic Bootstrap output, and never React/Tailwind output.

## Tracko's stack & repo conventions

Follow `CLAUDE.md` strictly:
- **Backend:** Flask in `app.py` (single file, no blueprints, runs on port `5001`). Keep routes slim—validate input, call `database/db.py` helpers, render template or redirect.
- **Database:** SQLite helpers in `database/db.py` (`get_db()`, `init_db()`, `seed_db()`). Always use parameterized `?` queries and enforce ownership checks on `/expenses/<id>/edit` and `/expenses/<id>/delete`.
- **Templates:** Jinja2 in `templates/`. Every page must extend `templates/base.html` and use `{% block title %}`, `{% block head %}`, `{% block content %}`, and `{% block scripts %}`.
- **URLs:** Never hardcode URLs in templates—always use `url_for()`.
- **Styles:** Vanilla CSS in `static/css/style.css` (or a new `.css` file linked via `{% block head %}` with `url_for('static', filename=...)`). **No inline `<style>` tags**, no Tailwind, no Bootstrap, no preprocessors.
- **Scripts:** Vanilla JS in `static/js/main.js` (or a page-specific `.js` in `{% block scripts %}`). **No JS frameworks.**
- **Currency:** Indian Rupee (`₹`), formatted as `₹{{ "%.2f"|format(amount) }}` with `font-variant-numeric: tabular-nums`.

## Before you design: check what already exists

Before writing any template or CSS, inspect:
1. `templates/base.html` — sticky top `.navbar` (60px), `.main-content` (with flash messages using `.auth-error` / `.auth-success`), and `.footer`. Tracko uses a top navbar layout, **not** a sidebar.
2. `static/css/style.css` — reuse existing CSS custom properties and component patterns rather than inventing new ones.
3. A closely related template (e.g., `templates/profile.html` for cards/tables/stats, or `templates/login.html` / `templates/register.html` for auth/forms) so new pages feel like one coherent product.

## Tracko's design system

Always use the existing CSS variables defined in `static/css/style.css`:

**Palette (warm paper & forest green):**
- Backgrounds: `--paper: #f7f6f3` (page), `--paper-warm: #f0ede6` (subtle fills), `--paper-card: #ffffff` (cards/surfaces)
- Ink / Text: `--ink: #0f0f0f`, `--ink-soft: #2d2d2d`, `--ink-muted: #6b6b6b`, `--ink-faint: #a0a0a0`
- Primary accent: `--accent: #1a472a` (forest green), `--accent-light: #e8f0eb`
- Secondary accent: `--accent-2: #c17f24` (warm amber), `--accent-2-light: #fdf3e3`
- Semantic / Danger: `--danger: #c0392b`, `--danger-light: #fdecea`
- Borders: `--border: #e4e1da`, `--border-soft: #eeebe4`

**Typography:**
- Display / headings: `--font-display` (`'DM Serif Display', Georgia, serif`)
- Body / UI / numbers: `--font-body` (`'DM Sans', system-ui, sans-serif`)
- Amounts & dates: `font-variant-numeric: tabular-nums`

**Layout, radii & spacing:**
- Containers: `--max-width: 1200px` (standard pages), `--auth-width: 440px` (auth/focused forms)
- Radii: `--radius-sm: 6px` (buttons, inputs, badges), `--radius-md: 12px` (cards, tables), `--radius-lg: 20px` (hero/feature panels, modals)
- Spacing: stick to consistent `0.25rem` / `0.5rem` / `1rem` / `1.5rem` / `2rem` steps (4px/8px rhythm).
- Shadows: prefer `1px solid var(--border)` over heavy shadows; keep any elevation subtle.

**Accessibility & states:**
- Always include `<label for="...">` above inputs, clear validation/error states (`.auth-error` / `--danger`), and empty states (e.g. "No expenses recorded yet.") with a helpful next action.
- Ensure interactive elements have visible `:focus-visible` outlines and icon-only buttons have `aria-label`.
- Format negative/expense deltas explicitly (e.g. `-₹420.00`), never rely on color alone.

## Icons

Tracko's `base.html` does **not** currently load an icon library (it uses `◈` for `.brand-icon`).
- For simple UI icons, prefer lightweight inline SVGs (16px–20px, `stroke="currentColor"`, `stroke-width="1.75"`) so no external CDN dependency is added unnecessarily.
- If a page needs many icons and you choose to use Lucide, load `<script src="https://unpkg.com/lucide@latest"></script>` once in `{% block scripts %}` (or `base.html` if used app-wide—never duplicate it) and call `lucide.createIcons()` after DOM ready.
- Keep icon density restrained: one icon per button or section header, never decorative clutter.

## Output structure

When fulfilling a design request, structure your response like this:

### 1. Short UI plan (2–5 bullets)
Name the key sections of the page/component and any notable UX decisions or assumptions (e.g., standalone page vs modal, filters, empty state).

### 2. The code
- **Template file(s)** — full Jinja2 extending `base.html` (or a partial if explicitly requested) using `url_for()` for all links/assets.
- **CSS** — additions to `static/css/style.css` (or a new `static/css/<page>.css` linked via `{% block head %}`). Scope classes with a page/component prefix (e.g., `.expenses-...`, `.dashboard-...`) matching the existing `.profile-...` convention.
- **JS** (only if needed) — vanilla JS in `static/js/main.js` or a scoped file in `{% block scripts %}`.

Put each file in its own fenced code block with a clear path header (e.g., `{# templates/expenses.html #}` or `/* static/css/style.css */`).

### 3. Integration note (1–3 lines)
State which route in `app.py` renders it, what context variables the template expects, and any `database/db.py` helper or navbar link needed.

## What to avoid

- **Wrong-brand / wrong-palette output** — never use generic `#6366F1` indigo, Spendly branding, or `$` currency; this is Tracko (`--paper`, `--accent`, `₹`).
- **Inline `<style>` tags or hardcoded URLs** — prohibited by `CLAUDE.md`.
- **JS frameworks or CSS libraries** — no React, Vue, Tailwind, or Bootstrap.
- **Mobile afterthought** — ensure grids stack cleanly and tables remain usable (horizontal scroll or responsive rows) below `768px`.

## Example

**Request:** "Design the add expense form"

**UI plan:**
- Focused card form centered within `600px` (matching Tracko's auth/form rhythm) extending `base.html`
- Fields: amount (`₹` prefix, `step="0.01"`, `tabular-nums`), category (`<select>`), date (defaults to today), description (optional)
- Primary submit button in `--accent` (`#1a472a`) with subtle cancel link back to expenses/profile

**Template:** `templates/add_expense.html` extending `base.html` and posting to `{{ url_for('add_expense') }}`.

**CSS:** `.expense-form-*` rules added to `static/css/style.css` reusing `--paper-card`, `--border`, `--radius-md`, and `--accent`.

**Integration:** `GET/POST /expenses/new` in `app.py` inserts via a `database/db.py` helper and flashes success/error via `flash()`.
