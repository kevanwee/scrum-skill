import sqlite3
import os
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, g

app = Flask(__name__)
app.secret_key = "toollibrary-secret-2024"

DB_PATH = os.path.join(os.path.dirname(__file__), "library.db")
LOAN_DAYS = 14  # default borrow period


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS tools (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            category TEXT DEFAULT 'General'
        );
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tool_id INTEGER NOT NULL REFERENCES tools(id),
            borrower TEXT NOT NULL,
            borrowed_on TEXT NOT NULL,
            due_on TEXT NOT NULL,
            returned_on TEXT
        );
    """)
    # Seed starter tools if the table is empty
    if db.execute("SELECT COUNT(*) FROM tools").fetchone()[0] == 0:
        starter = [
            ("Electric Drill", "Cordless 18V drill with bits", "Power Tools"),
            ("Circular Saw", "7-1/4 inch circular saw", "Power Tools"),
            ("Jigsaw", "Variable-speed jigsaw", "Power Tools"),
            ("Orbital Sander", "Random-orbit sander with dust bag", "Power Tools"),
            ("Extension Ladder", "24 ft aluminium extension ladder", "Ladders"),
            ("Step Ladder", "6 ft fibreglass step ladder", "Ladders"),
            ("Lawnmower", "Push petrol lawnmower", "Garden"),
            ("Hedge Trimmer", "Electric hedge trimmer, 18 inch blade", "Garden"),
            ("Wheelbarrow", "Steel tray builder's wheelbarrow", "Garden"),
            ("Pressure Washer", "1800W electric pressure washer", "Garden"),
            ("Wet/Dry Vacuum", "20L shop vac", "Cleaning"),
            ("Tile Cutter", "Manual tile cutter 450 mm", "Tiling"),
            ("Hammer Drill", "SDS+ rotary hammer drill", "Power Tools"),
            ("Stud Finder", "Electronic stud finder", "Hand Tools"),
            ("Spirit Level", "120 cm aluminium spirit level", "Hand Tools"),
        ]
        db.executemany(
            "INSERT INTO tools (name, description, category) VALUES (?,?,?)", starter
        )
    db.commit()
    db.close()


# ── helpers ──────────────────────────────────────────────────────────────────

def available_tools(db):
    return db.execute("""
        SELECT t.id, t.name, t.description, t.category
        FROM tools t
        WHERE t.id NOT IN (
            SELECT tool_id FROM loans WHERE returned_on IS NULL
        )
        ORDER BY t.category, t.name
    """).fetchall()


def on_loan(db):
    return db.execute("""
        SELECT l.id AS loan_id, t.name, t.category, l.borrower,
               l.borrowed_on, l.due_on,
               CASE WHEN l.due_on < date('now') THEN 1 ELSE 0 END AS overdue
        FROM loans l JOIN tools t ON l.tool_id = t.id
        WHERE l.returned_on IS NULL
        ORDER BY l.due_on
    """).fetchall()


# ── routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    db = get_db()
    available = available_tools(db)
    loans = on_loan(db)
    overdue_count = sum(1 for l in loans if l["overdue"])
    return render_template("index.html",
                           available=available,
                           loans=loans,
                           overdue_count=overdue_count)


@app.route("/borrow/<int:tool_id>", methods=["GET", "POST"])
def borrow(tool_id):
    db = get_db()
    tool = db.execute("SELECT * FROM tools WHERE id=?", (tool_id,)).fetchone()
    if not tool:
        flash("Tool not found.", "error")
        return redirect(url_for("index"))

    # Make sure it's still available
    active = db.execute(
        "SELECT id FROM loans WHERE tool_id=? AND returned_on IS NULL", (tool_id,)
    ).fetchone()
    if active:
        flash(f"'{tool['name']}' is already on loan.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        borrower = request.form.get("borrower", "").strip()
        days = int(request.form.get("days", LOAN_DAYS))
        if not borrower:
            flash("Please enter your name.", "error")
            return render_template("borrow.html", tool=tool, default_days=LOAN_DAYS)
        today = date.today()
        due = today + timedelta(days=days)
        db.execute(
            "INSERT INTO loans (tool_id, borrower, borrowed_on, due_on) VALUES (?,?,?,?)",
            (tool_id, borrower, today.isoformat(), due.isoformat()),
        )
        db.commit()
        flash(f"You borrowed '{tool['name']}'. Please return it by {due.strftime('%d %b %Y')}.", "success")
        return redirect(url_for("index"))

    return render_template("borrow.html", tool=tool, default_days=LOAN_DAYS)


@app.route("/return/<int:loan_id>", methods=["POST"])
def return_tool(loan_id):
    db = get_db()
    loan = db.execute(
        "SELECT l.*, t.name FROM loans l JOIN tools t ON l.tool_id=t.id WHERE l.id=?",
        (loan_id,)
    ).fetchone()
    if not loan or loan["returned_on"]:
        flash("Loan not found or already returned.", "error")
        return redirect(url_for("index"))
    db.execute(
        "UPDATE loans SET returned_on=? WHERE id=?",
        (date.today().isoformat(), loan_id),
    )
    db.commit()
    flash(f"'{loan['name']}' returned. Thanks!", "success")
    return redirect(url_for("index"))


@app.route("/history")
def history():
    db = get_db()
    rows = db.execute("""
        SELECT t.name, t.category, l.borrower,
               l.borrowed_on, l.due_on, l.returned_on,
               CASE WHEN l.returned_on IS NULL AND l.due_on < date('now')
                    THEN 1 ELSE 0 END AS overdue
        FROM loans l JOIN tools t ON l.tool_id = t.id
        ORDER BY l.id DESC
        LIMIT 200
    """).fetchall()
    return render_template("history.html", rows=rows)


@app.route("/manage", methods=["GET", "POST"])
def manage():
    db = get_db()
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            name = request.form.get("name", "").strip()
            desc = request.form.get("description", "").strip()
            cat = request.form.get("category", "General").strip()
            if name:
                db.execute(
                    "INSERT INTO tools (name, description, category) VALUES (?,?,?)",
                    (name, desc, cat),
                )
                db.commit()
                flash(f"Added '{name}'.", "success")
        elif action == "delete":
            tid = request.form.get("tool_id")
            active = db.execute(
                "SELECT id FROM loans WHERE tool_id=? AND returned_on IS NULL", (tid,)
            ).fetchone()
            if active:
                flash("Cannot delete a tool that is currently on loan.", "error")
            else:
                db.execute("DELETE FROM tools WHERE id=?", (tid,))
                db.commit()
                flash("Tool removed.", "success")
        return redirect(url_for("manage"))

    tools = db.execute("SELECT * FROM tools ORDER BY category, name").fetchall()
    # mark which are on loan
    on_loan_ids = {
        r["tool_id"]
        for r in db.execute("SELECT tool_id FROM loans WHERE returned_on IS NULL").fetchall()
    }
    return render_template("manage.html", tools=tools, on_loan_ids=on_loan_ids)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
