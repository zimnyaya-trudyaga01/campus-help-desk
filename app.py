import secrets
import sqlite3
from pathlib import Path

from flask import Flask, abort, current_app, flash, g, redirect, render_template
from flask import request, session, url_for


CATEGORIES = ("Account access", "Wi-Fi", "Software", "Equipment")
STATUSES = ("Open", "In progress", "Resolved")


def get_db():
    """Reuse one SQLite connection throughout each request."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=Path(app.instance_path) / "tickets.sqlite",
        SECRET_KEY=secrets.token_hex(32),
    )
    if test_config:
        app.config.update(test_config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)

    with app.app_context():
        with app.open_resource("schema.sql") as schema:
            get_db().executescript(schema.read().decode("utf-8"))

    @app.before_request
    def check_form_token():
        if "form_token" not in session:
            session["form_token"] = secrets.token_urlsafe(32)
        if request.method == "POST":
            token = request.form.get("form_token", "")
            if not secrets.compare_digest(session["form_token"].encode(), token.encode()):
                abort(400, "Invalid form token. Reload the ticket board.")

    @app.get("/")
    def board():
        status = request.args.get("status", "")
        category = request.args.get("category", "")
        if status not in ("", *STATUSES) or category not in ("", *CATEGORIES):
            abort(400, "Unknown ticket filter.")
        tickets = get_db().execute(
            """
            SELECT id, title, description, category, status, created_at
            FROM ticket
            WHERE (? = '' OR status = ?) AND (? = '' OR category = ?)
            ORDER BY id DESC
            """,
            (status, status, category, category),
        ).fetchall()
        return render_template(
            "board.html", tickets=tickets, statuses=STATUSES, categories=CATEGORIES,
            active_status=status, active_category=category,
        )

    @app.post("/tickets")
    def add_ticket():
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "")
        if not 1 <= len(title) <= 100 or not 1 <= len(description) <= 1500:
            abort(400, "Enter a title of 1–100 characters and details of 1–1500 characters.")
        if category not in CATEGORIES:
            abort(400, "Choose a ticket category.")
        db = get_db()
        db.execute(
            "INSERT INTO ticket (title, description, category) VALUES (?, ?, ?)",
            (title, description, category),
        )
        db.commit()
        flash("Ticket created.")
        return redirect(url_for("board"), code=303)

    @app.post("/tickets/<int:ticket_id>/status")
    def update_status(ticket_id):
        status = request.form.get("status", "")
        if status not in STATUSES:
            abort(400, "Choose a valid ticket status.")
        db = get_db()
        result = db.execute("UPDATE ticket SET status = ? WHERE id = ?", (status, ticket_id))
        if result.rowcount == 0:
            abort(404, "Ticket not found.")
        db.commit()
        flash(f"Ticket #{ticket_id} updated.")
        return redirect(url_for("board"), code=303)

    return app
