import os
from datetime import date

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    abort,
)
from werkzeug.security import check_password_hash
from database.db import (
    EXPENSE_CATEGORIES,
    get_db,
    init_db,
    seed_db,
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_user_expense_summary,
    get_expenses_by_user,
    get_expense_by_id,
    create_expense,
    update_expense,
    delete_expense as db_delete_expense,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Helpers                                                             #
# ------------------------------------------------------------------ #

def _validate_expense_form(form):
    """Validates expense form inputs and returns (cleaned_data, error_message)."""
    raw_amount = form.get("amount", "").strip()
    category = form.get("category", "").strip()
    expense_date = form.get("date", "").strip()
    description = form.get("description", "").strip()

    try:
        amount = float(raw_amount)
    except (TypeError, ValueError):
        return None, "Please enter a valid numeric amount."

    if amount <= 0:
        return None, "Amount must be greater than zero."

    if category not in EXPENSE_CATEGORIES:
        return None, "Please select a valid category."

    try:
        date.fromisoformat(expense_date)
    except ValueError:
        return None, "Please enter a valid date."

    if len(description) > 120:
        return None, "Description must be 120 characters or fewer."

    return {
        "amount": round(amount, 2),
        "category": category,
        "date": expense_date,
        "description": description,
    }, None


def _parse_profile_date_filters(args):
    """Parses and validates optional start_date and end_date query params."""
    raw_start = args.get("start_date", "").strip()
    raw_end = args.get("end_date", "").strip()

    parsed_start = None
    parsed_end = None

    try:
        if raw_start:
            parsed_start = date.fromisoformat(raw_start)
        if raw_end:
            parsed_end = date.fromisoformat(raw_end)
    except ValueError:
        return None, None, "Please enter valid dates in YYYY-MM-DD format."

    if parsed_start and parsed_end and parsed_start > parsed_end:
        return None, None, "Start date cannot be after end date."

    return (
        parsed_start.isoformat() if parsed_start else None,
        parsed_end.isoformat() if parsed_end else None,
        None,
    )


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password or not confirm_password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        user = create_user(name, email, password)
        if user is None:
            flash("Email already registered.", "error")
            return render_template("register.html")

        session["user_id"] = user["id"]
        flash("Account created successfully. Welcome to Tracko!", "success")
        return redirect(url_for("landing"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html")

        user = get_user_by_email(email)
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid credentials.", "error")
            return render_template("login.html")

        session["user_id"] = user["id"]
        flash("Welcome back!", "success")
        return redirect(url_for("landing"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("landing"))


@app.route("/profile")
def profile():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in to view your profile.", "error")
        return redirect(url_for("login"))

    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        flash("Please sign in again.", "error")
        return redirect(url_for("login"))

    start_date, end_date, filter_error = _parse_profile_date_filters(request.args)
    if filter_error:
        flash(filter_error, "error")

    summary = get_user_expense_summary(
        user["id"],
        start_date=start_date,
        end_date=end_date,
    )
    return render_template(
        "profile.html",
        user=user,
        summary=summary,
        start_date=start_date or "",
        end_date=end_date or "",
    )


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Expense routes                                                      #
# ------------------------------------------------------------------ #

@app.route("/expenses")
def expenses():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in to view your expenses.", "error")
        return redirect(url_for("login"))

    selected_category = request.args.get("category", "All").strip() or "All"
    search = request.args.get("q", "").strip()
    items = get_expenses_by_user(user_id, category=selected_category, search=search)
    total_filtered = sum(float(item["amount"]) for item in items)

    return render_template(
        "expenses.html",
        expenses=items,
        categories=EXPENSE_CATEGORIES,
        selected_category=selected_category,
        search=search,
        total_filtered=total_filtered,
    )


@app.route("/expenses/add", methods=["GET", "POST"])
def add_expense():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in to add an expense.", "error")
        return redirect(url_for("login"))

    today_str = date.today().isoformat()
    if request.method == "POST":
        cleaned, error = _validate_expense_form(request.form)
        if error:
            flash(error, "error")
            return render_template(
                "add_expense.html",
                categories=EXPENSE_CATEGORIES,
                form_data=request.form,
                today=today_str,
            )

        create_expense(
            user_id,
            cleaned["amount"],
            cleaned["category"],
            cleaned["date"],
            cleaned["description"],
        )
        flash("Expense added.", "success")
        return redirect(url_for("expenses"))

    return render_template(
        "add_expense.html",
        categories=EXPENSE_CATEGORIES,
        form_data={},
        today=today_str,
    )


@app.route("/expenses/<int:id>/edit", methods=["GET", "POST"])
def edit_expense(id):
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in to edit an expense.", "error")
        return redirect(url_for("login"))

    expense = get_expense_by_id(id)
    if expense is None:
        abort(404)
    if expense["user_id"] != user_id:
        abort(403)

    if request.method == "POST":
        cleaned, error = _validate_expense_form(request.form)
        if error:
            flash(error, "error")
            return render_template(
                "edit_expense.html",
                expense=expense,
                categories=EXPENSE_CATEGORIES,
                form_data=request.form,
            )

        update_expense(
            id,
            cleaned["amount"],
            cleaned["category"],
            cleaned["date"],
            cleaned["description"],
        )
        flash("Expense updated.", "success")
        return redirect(url_for("expenses"))

    return render_template(
        "edit_expense.html",
        expense=expense,
        categories=EXPENSE_CATEGORIES,
        form_data=dict(expense),
    )


@app.route("/expenses/<int:id>/delete", methods=["POST"])
def delete_expense(id):
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in to delete an expense.", "error")
        return redirect(url_for("login"))

    expense = get_expense_by_id(id)
    if expense is None:
        abort(404)
    if expense["user_id"] != user_id:
        abort(403)

    db_delete_expense(id)
    flash("Expense deleted.", "success")
    return redirect(url_for("expenses"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
