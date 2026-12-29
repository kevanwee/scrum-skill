import os
import sqlite3
from datetime import datetime
from flask import Flask, g, render_template, request, redirect, url_for, flash
from db import init_db, get_db, get_tools, get_tool, get_active_loan, create_loan as db_create_loan, return_loan as db_return_loan, get_overdue_loans


def create_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = "tool-library-dev-secret"
    app.config["DATABASE"] = db_path or os.environ.get("DATABASE", "library.db")

    with app.app_context():
        init_db(app.config["DATABASE"])

    @app.teardown_appcontext
    def close_db(e=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def get_conn():
        if "db" not in g:
            g.db = get_db(app.config["DATABASE"])
        return g.db

    app._get_conn = get_conn

    @app.route("/")
    def index():
        return render_template("index.html", tools=get_tools(get_conn()))

    @app.route("/borrow/<int:tool_id>", methods=["GET", "POST"])
    def borrow(tool_id):
        conn = get_conn()
        tool = get_tool(conn, tool_id)
        if tool is None:
            flash("Tool not found.", "error")
            return redirect(url_for("index"))
        if request.method == "POST":
            if get_active_loan(conn, tool_id) is not None:
                return render_template("borrow.html", tool=tool, error="That tool is already borrowed.")
            name = request.form.get("borrower_name", "").strip()
            if not name:
                return render_template("borrow.html", tool=tool, error="Please enter your name.")
            try:
                db_create_loan(conn, tool_id, name)
            except sqlite3.IntegrityError:
                return render_template("borrow.html", tool=tool, error="That tool is already borrowed.")
            flash(f"You borrowed {tool['name']}. Please return it within 7 days.", "success")
            return redirect(url_for("index"))
        if get_active_loan(conn, tool_id) is not None:
            flash("That tool is already borrowed.", "error")
            return redirect(url_for("index"))
        return render_template("borrow.html", tool=tool, error=None)

    @app.route("/overdue")
    def overdue():
        conn = get_conn()
        rows = get_overdue_loans(conn)
        loans = []
        now = datetime.utcnow()
        for row in rows:
            loan = dict(row)
            loan["days_overdue"] = max(0, (now - datetime.fromisoformat(loan["due_date"])).days)
            loans.append(loan)
        return render_template("overdue.html", loans=loans)

    @app.route("/return/<int:tool_id>", methods=["POST"])
    def return_tool(tool_id):
        conn = get_conn()
        loan = get_active_loan(conn, tool_id)
        if loan is None:
            flash("No active loan found for that tool.", "error")
        else:
            db_return_loan(conn, loan["id"])
            tool = get_tool(conn, tool_id)
            flash(f"{tool['name']} has been returned. Thank you!", "success")
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
