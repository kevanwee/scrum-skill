import sqlite3
import os
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash, g


SEED_TOOLS = ["Hammer", "Drill", "Ladder", "Lawnmower", "Wheelbarrow"]


def create_app(config=None):
    app = Flask(__name__)
    app.config["DATABASE"] = "library.db"
    app.config["SECRET_KEY"] = "tool-library-secret"
    app.config["TODAY_FN"] = date.today
    if config:
        app.config.update(config)

    def get_db():
        db = getattr(g, "_database", None)
        if db is None:
            db = g._database = sqlite3.connect(app.config["DATABASE"])
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA journal_mode=WAL")
        return db

    @app.teardown_appcontext
    def close_connection(exception):
        db = getattr(g, "_database", None)
        if db is not None:
            db.close()

    @app.route("/")
    def index():
        db = get_db()
        tools = db.execute("SELECT * FROM tools ORDER BY name COLLATE NOCASE").fetchall()
        today = app.config["TODAY_FN"]()
        overdue_list = []
        overdue_ids = set()
        for tool in tools:
            if tool["borrower_name"] and tool["borrowed_at"]:
                days = (today - date.fromisoformat(tool["borrowed_at"])).days
                if days > 7:
                    overdue_list.append({
                        "id": tool["id"],
                        "name": tool["name"],
                        "borrower_name": tool["borrower_name"],
                        "days_overdue": days - 7,
                    })
                    overdue_ids.add(tool["id"])
        return render_template("index.html", tools=tools, overdue_list=overdue_list, overdue_ids=overdue_ids)

    @app.route("/borrow/<int:tool_id>", methods=["GET", "POST"])
    def borrow(tool_id):
        db = get_db()
        tool = db.execute("SELECT * FROM tools WHERE id=?", (tool_id,)).fetchone()
        if tool is None:
            return redirect(url_for("index"))
        if request.method == "POST":
            name = request.form.get("borrower_name", "").strip()
            if not name or len(name) > 60:
                flash("Enter a name of up to 60 characters")
                return render_template("borrow.html", tool=tool), 200
            today = app.config["TODAY_FN"]().isoformat()
            cur = db.execute(
                "UPDATE tools SET borrower_name=?, borrowed_at=? WHERE id=? AND borrower_name IS NULL",
                (name, today, tool_id),
            )
            db.commit()
            if cur.rowcount == 0:
                refreshed = db.execute("SELECT * FROM tools WHERE id=?", (tool_id,)).fetchone()
                flash(f"That tool was just borrowed by {refreshed['borrower_name']}")
                return render_template("borrow.html", tool=refreshed), 200
            return redirect(url_for("index"))
        return render_template("borrow.html", tool=tool)

    @app.route("/return/<int:tool_id>", methods=["POST"])
    def return_tool(tool_id):
        db = get_db()
        db.execute(
            "UPDATE tools SET borrower_name=NULL, borrowed_at=NULL WHERE id=?",
            (tool_id,),
        )
        db.commit()
        return redirect(url_for("index"))

    @app.route("/manage", methods=["GET", "POST"])
    def manage():
        db = get_db()
        if request.method == "POST":
            name = request.form.get("tool_name", "").strip()
            if not name or len(name) > 60:
                flash("Enter a tool name of up to 60 characters")
                tools = db.execute("SELECT * FROM tools ORDER BY name COLLATE NOCASE").fetchall()
                return render_template("manage.html", tools=tools), 200
            existing = db.execute(
                "SELECT name FROM tools WHERE name=? COLLATE NOCASE", (name,)
            ).fetchone()
            if existing:
                flash(f"A tool called '{name}' already exists")
                tools = db.execute("SELECT * FROM tools ORDER BY name COLLATE NOCASE").fetchall()
                return render_template("manage.html", tools=tools), 200
            db.execute("INSERT INTO tools (name) VALUES (?)", (name,))
            db.commit()
            return redirect(url_for("manage"))
        tools = db.execute("SELECT * FROM tools ORDER BY name COLLATE NOCASE").fetchall()
        return render_template("manage.html", tools=tools)

    @app.route("/manage/remove/<int:tool_id>", methods=["POST"])
    def remove_tool(tool_id):
        db = get_db()
        tool = db.execute("SELECT * FROM tools WHERE id=?", (tool_id,)).fetchone()
        if tool and tool["borrower_name"]:
            flash("Cannot remove a borrowed tool")
            return redirect(url_for("manage"))
        db.execute("DELETE FROM tools WHERE id=? AND borrower_name IS NULL", (tool_id,))
        db.commit()
        return redirect(url_for("manage"))

    return app


def init_db(app, seed=True):
    with sqlite3.connect(app.config["DATABASE"]) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                borrower_name TEXT,
                borrowed_at TEXT
            )
        """)
        db.commit()
        if seed:
            count = db.execute("SELECT COUNT(*) FROM tools").fetchone()[0]
            if count == 0:
                for name in SEED_TOOLS:
                    db.execute("INSERT OR IGNORE INTO tools (name) VALUES (?)", (name,))
                db.commit()


if __name__ == "__main__":
    app = create_app()
    init_db(app)
    app.run(debug=False, host="0.0.0.0", port=5000)
