import sqlite3
from datetime import datetime, date, timedelta
from flask import Flask, g, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "neighbourhood-tools-2024"
DATABASE = "neighbourhood_tools.db"

SEED_TOOLS = [
    ("Power Drill", "Cordless drill/driver, 18V with bits", "Power Tools"),
    ("Circular Saw", "Corded circular saw, 7¼\"", "Power Tools"),
    ("Jigsaw", "Corded jigsaw with blades", "Power Tools"),
    ("Orbital Sander", "Random orbital sander with pads", "Power Tools"),
    ("Heat Gun", "Variable temperature heat gun", "Power Tools"),
    ("Angle Grinder", "4½\" angle grinder", "Power Tools"),
    ("Step Ladder", "6-foot aluminium step ladder", "Ladders"),
    ("Extension Ladder", "24-foot extension ladder", "Ladders"),
    ("Pressure Washer", "Electric pressure washer, 1800W", "Garden"),
    ("Lawnmower", "Electric push mower", "Garden"),
    ("Hedge Trimmer", "Cordless hedge trimmer", "Garden"),
    ("Wheelbarrow", "Steel wheelbarrow, 90 L", "Garden"),
    ("Leaf Blower", "Cordless leaf blower", "Garden"),
    ("Tile Cutter", "Manual tile cutter, 60 cm", "Tiling"),
    ("Wet/Dry Vacuum", "Shop vac, 20 L", "Cleaning"),
    ("Stud Finder", "Digital stud finder", "Hand Tools"),
    ("Spirit Level", "1.2 m spirit level", "Hand Tools"),
    ("Pipe Cutter", "Copper pipe cutter set", "Plumbing"),
    ("Drain Snake", "Hand drain snake, 25 ft", "Plumbing"),
    ("Paint Sprayer", "Electric HVLP paint sprayer", "Painting"),
]


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
    return db


@app.teardown_appcontext
def close_db(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute("PRAGMA foreign_keys = ON")
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS tools (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT,
            category    TEXT
        )
    """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS borrows (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            tool_id        INTEGER NOT NULL,
            borrower_name  TEXT NOT NULL,
            borrowed_at    TEXT NOT NULL,
            due_date       TEXT NOT NULL,
            returned_at    TEXT,
            FOREIGN KEY (tool_id) REFERENCES tools(id)
        )
    """
    )
    if db.execute("SELECT COUNT(*) FROM tools").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO tools (name, description, category) VALUES (?, ?, ?)",
            SEED_TOOLS,
        )
    db.commit()
    db.close()


# ── routes ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    db = get_db()
    rows = db.execute(
        """
        SELECT t.id, t.name, t.description, t.category,
               b.id   AS borrow_id,
               b.borrower_name,
               b.due_date,
               b.borrowed_at
        FROM tools t
        LEFT JOIN borrows b ON b.tool_id = t.id AND b.returned_at IS NULL
        ORDER BY t.category, t.name
        """
    ).fetchall()

    today = date.today().isoformat()
    overdue_count = sum(
        1 for r in rows if r["borrow_id"] and r["due_date"] < today
    )
    available_count = sum(1 for r in rows if not r["borrow_id"])
    borrowed_count = sum(1 for r in rows if r["borrow_id"])

    # group by category
    categories = {}
    for row in rows:
        cat = row["category"] or "Other"
        categories.setdefault(cat, []).append(row)

    return render_template(
        "index.html",
        categories=categories,
        today=today,
        overdue_count=overdue_count,
        available_count=available_count,
        borrowed_count=borrowed_count,
    )


@app.route("/borrow/<int:tool_id>", methods=["GET", "POST"])
def borrow(tool_id):
    db = get_db()
    tool = db.execute("SELECT * FROM tools WHERE id = ?", (tool_id,)).fetchone()
    if not tool:
        return redirect(url_for("index"))

    active = db.execute(
        "SELECT * FROM borrows WHERE tool_id = ? AND returned_at IS NULL", (tool_id,)
    ).fetchone()
    if active:
        flash(f"<strong>{tool['name']}</strong> is already borrowed.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        due_date = request.form.get("due_date", "").strip()
        errors = []
        if not name:
            errors.append("Please enter your name.")
        if not due_date:
            errors.append("Please choose a return date.")
        elif due_date < date.today().isoformat():
            errors.append("Return date must be today or later.")
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            db.execute(
                "INSERT INTO borrows (tool_id, borrower_name, borrowed_at, due_date) "
                "VALUES (?, ?, ?, ?)",
                (tool_id, name, datetime.now().isoformat(), due_date),
            )
            db.commit()
            flash(
                f"<strong>{tool['name']}</strong> borrowed by <strong>{name}</strong>."
                f" Due back <strong>{due_date}</strong>.",
                "success",
            )
            return redirect(url_for("index"))

    default_due = (date.today() + timedelta(days=7)).isoformat()
    return render_template("borrow.html", tool=tool, default_due=default_due)


@app.route("/return/<int:borrow_id>", methods=["POST"])
def return_tool(borrow_id):
    db = get_db()
    row = db.execute(
        "SELECT b.*, t.name AS tool_name FROM borrows b "
        "JOIN tools t ON t.id = b.tool_id WHERE b.id = ?",
        (borrow_id,),
    ).fetchone()
    if row and not row["returned_at"]:
        db.execute(
            "UPDATE borrows SET returned_at = ? WHERE id = ?",
            (datetime.now().isoformat(), borrow_id),
        )
        db.commit()
        flash(
            f"<strong>{row['tool_name']}</strong> returned."
            f" Thanks, <strong>{row['borrower_name']}</strong>!",
            "success",
        )
    return redirect(url_for("index"))


@app.route("/overdue")
def overdue():
    db = get_db()
    today = date.today().isoformat()
    items = db.execute(
        """
        SELECT b.id, b.borrower_name, b.borrowed_at, b.due_date,
               t.name AS tool_name, t.category,
               CAST(julianday(?) - julianday(b.due_date) AS INTEGER) AS days_overdue
        FROM borrows b
        JOIN tools t ON t.id = b.tool_id
        WHERE b.returned_at IS NULL AND b.due_date < ?
        ORDER BY b.due_date
        """,
        (today, today),
    ).fetchall()
    return render_template("overdue.html", items=items, today=today)


@app.route("/history")
def history():
    db = get_db()
    items = db.execute(
        """
        SELECT b.borrower_name, b.borrowed_at, b.due_date, b.returned_at,
               t.name AS tool_name
        FROM borrows b
        JOIN tools t ON t.id = b.tool_id
        WHERE b.returned_at IS NOT NULL
        ORDER BY b.returned_at DESC
        LIMIT 100
        """
    ).fetchall()
    return render_template("history.html", items=items)


if __name__ == "__main__":
    init_db()
    print("\n  Neighbourhood Tool Library")
    print("  Running at  http://localhost:5000\n")
    app.run(debug=False, host="127.0.0.1", port=5000)
