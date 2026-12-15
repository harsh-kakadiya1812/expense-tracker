---
description: Create a single dummy user in the database
allowed-tools: Read, Bash(.\venv\Scripts\python.exe:*), Bash(python:*)
---

Read database/db.py to understand the users table
schema, DATABASE path, and connection setup.

Then run an inline Python script via `.\venv\Scripts\python.exe -c` that:

1. Generates a realistic random Indian user using your
   own knowledge of common Indian names across regions:
   - Name: a realistic Indian first + last name
   - Email: derived from the name with a random 2-3 digit
     number suffix (e.g. rahul.sharma91@gmail.com)
   - Password: "password123" hashed with werkzeug's
     generate_password_hash

2. Connects to the SQLite database (either via `get_db()` inside
   `with app.app_context():`, or directly via `sqlite3.connect(DATABASE)`
   with `PRAGMA foreign_keys = ON`) and checks if the generated email
   already exists in `users`. If it does, regenerate until unique.

3. Inserts the user into `users` using a parameterized query
   (letting `created_at` use its default `datetime('now')`) and commits.

4. Prints confirmation:
   - id
   - name
   - email
