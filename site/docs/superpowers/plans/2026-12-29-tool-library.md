# Neighbourhood Tool Library Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a self-contained neighbourhood tool library website where visitors can browse tools, borrow them by entering their name, return them, and see which loans are overdue.

**Architecture:** Flask serves Jinja2 HTML templates backed by a SQLite database file (`library.db`) in the project root. All reads and writes go through `db.py`; `app.py` wires routes to that layer and renders templates. No JavaScript framework, no build step — just `python app.py`.

**Tech Stack:** Python 3.8+ · Flask · SQLite3 (stdlib) · Jinja2 (bundled with Flask) · pytest

**Spec:** This plan is self-documenting; no separate spec file.

## Global Constraints

- Python 3.8+ only; no package beyond Flask (and its bundled deps) is allowed.
- Database file: `library.db` in project root; path configurable via `DATABASE` env var, that string as default.
- Overdue threshold: 7 days from `borrowed_at`; `due_date` stored as `borrowed_at + timedelta(days=7)`.
- Borrower name must be non-empty after `.strip()`; reject with form re-render (not redirect) if blank.
- A tool with an open loan (`returned_at IS NULL`) cannot be borrowed again until returned.
- All dates stored as ISO-8601 strings; Python `datetime` used for arithmetic.
- Run command: `python app.py` starts the dev server on `http://localhost:5000`.
- Seed script: `python seed.py` inserts 20 tools only when the `tools` table is empty.

## Review Focus

1. **Borrowing an already-borrowed tool** — POST /borrow/<id> must re-render the form with a clear error, never create a second loan.
2. **Returning a tool with no active loan** — POST /return/<id> must handle gracefully (flash + redirect), no 500.
3. **Empty borrower name** — POST /borrow/<id> with blank/whitespace name must not create a loan; must re-render with an error.
4. **Overdue at exact 7-day boundary** — a loan with `due_date` exactly equal to now is overdue; one with `due_date` 1 second in the future is not.
5. **Tool available again after return** — a tool that has been borrowed and returned must show as available and be borrowable again.

---

## File Map

| File | Responsibility |
|------|---------------|
| `app.py` | Flask app factory, route handlers, flash messages |
| `db.py` | DB init, all SQL queries as named functions |
| `templates/base.html` | Shared layout: nav (Home, Overdue), flash messages, stylesheet link |
| `templates/index.html` | Tool grid: name, category, status badge, borrow/return action |
| `templates/borrow.html` | Borrow form: borrower name input, error display |
| `templates/overdue.html` | Table of overdue loans with days-overdue column |
| `static/style.css` | Minimal CSS; no framework |
| `seed.py` | Standalone script: inserts 20 tools if table is empty |
| `tests/conftest.py` | pytest fixtures: temp-DB test app + client |
| `tests/test_db.py` | Unit tests for all db.py functions |
| `tests/test_routes.py` | Integration tests for all routes |

---

### Task 1: Project scaffold, DB layer, and DB tests

**Files:**
- Create: `requirements.txt`
- Create: `db.py`
- Create: `app.py` (factory only, no routes)
- Create: `tests/__init__.py`
- Create: `tests/conftest.py`
- Create: `tests/test_db.py`

**Interfaces:**
- Produces:
  - `db.init_db(db_path: str) -> None` — creates tables if not exist
  - `db.get_db(db_path: str) -> sqlite3.Connection` — returns connection with `row_factory = sqlite3.Row`
  - `db.get_tools(conn) -> list[Row]` — all tools with computed `status` ("available"|"borrowed") and `active_loan_id` (int|None)
  - `db.get_tool(conn, tool_id: int) -> Row | None`
  - `db.get_active_loan(conn, tool_id: int) -> Row | None` — open loan where `returned_at IS NULL`
  - `db.create_loan(conn, tool_id: int, borrower_name: str) -> None` — sets `borrowed_at=now`, `due_date=now+7days`
  - `db.return_loan(conn, loan_id: int) -> None` — sets `returned_at=now`
  - `db.get_overdue_loans(conn) -> list[Row]` — open loans where `due_date < datetime('now')`, joined with `tools.name as tool_name`
  - `create_app(db_path: str | None = None) -> Flask` — factory used by tests; exposes `app._get_conn()` helper

- [ ] **Step 1: Create `requirements.txt`**

```
flask>=3.0,<4
pytest>=8,<9
```

- [ ] **Step 2: Write failing tests in `tests/test_db.py`**

```python
import sqlite3
from datetime import datetime, timedelta
import pytest
from db import (
    init_db, get_db, get_tools, get_tool,
    get_active_loan, create_loan, return_loan, get_overdue_loans,
)

DB = ":memory:"

def fresh():
    init_db(DB)
    return get_db(DB)

def test_init_creates_tables():
    conn = fresh()
    tables = {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()}
    assert {"tools", "loans"} <= tables

def test_get_tools_empty():
    conn = fresh()
    assert get_tools(conn) == []

def test_get_tools_available():
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Drill','Power drill','Power')")
    conn.commit()
    tools = get_tools(conn)
    assert len(tools) == 1
    assert tools[0]["status"] == "available"
    assert tools[0]["active_loan_id"] is None

def test_create_and_get_active_loan():
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Saw','Hand saw','Hand')")
    conn.commit()
    tool_id = conn.execute("SELECT id FROM tools").fetchone()["id"]
    create_loan(conn, tool_id, "Alice")
    loan = get_active_loan(conn, tool_id)
    assert loan is not None
    assert loan["borrower_name"] == "Alice"

def test_tool_shows_borrowed_after_loan():
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Hammer','','Hand')")
    conn.commit()
    tool_id = conn.execute("SELECT id FROM tools").fetchone()["id"]
    create_loan(conn, tool_id, "Bob")
    tools = get_tools(conn)
    assert tools[0]["status"] == "borrowed"
    assert tools[0]["active_loan_id"] is not None

def test_return_loan_clears_active():
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Wrench','','Hand')")
    conn.commit()
    tool_id = conn.execute("SELECT id FROM tools").fetchone()["id"]
    create_loan(conn, tool_id, "Carol")
    loan = get_active_loan(conn, tool_id)
    return_loan(conn, loan["id"])
    assert get_active_loan(conn, tool_id) is None

def test_tool_available_after_return():
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Level','','Measuring')")
    conn.commit()
    tool_id = conn.execute("SELECT id FROM tools").fetchone()["id"]
    create_loan(conn, tool_id, "Dave")
    loan = get_active_loan(conn, tool_id)
    return_loan(conn, loan["id"])
    tools = get_tools(conn)
    assert tools[0]["status"] == "available"

def test_overdue_loans():
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Spade','','Garden')")
    conn.commit()
    tool_id = conn.execute("SELECT id FROM tools").fetchone()["id"]
    past = (datetime.utcnow() - timedelta(days=8)).isoformat()
    due = (datetime.utcnow() - timedelta(days=1)).isoformat()
    conn.execute(
        "INSERT INTO loans (tool_id, borrower_name, borrowed_at, due_date) VALUES (?,?,?,?)",
        (tool_id, "Eve", past, due),
    )
    conn.commit()
    overdue = get_overdue_loans(conn)
    assert len(overdue) == 1
    assert overdue[0]["borrower_name"] == "Eve"
    assert overdue[0]["tool_name"] == "Spade"

def test_not_overdue_within_7_days():
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Rake','','Garden')")
    conn.commit()
    tool_id = conn.execute("SELECT id FROM tools").fetchone()["id"]
    create_loan(conn, tool_id, "Frank")
    assert get_overdue_loans(conn) == []

def test_get_tool_returns_none_for_missing():
    conn = fresh()
    assert get_tool(conn, 9999) is None
```

- [ ] **Step 3: Run tests to confirm they fail**

```bash
cd /home/user/runs/b2/site && pip install -r requirements.txt -q && pytest tests/test_db.py -v 2>&1 | head -30
```
Expected: ImportError or collection errors (db.py does not exist).

- [ ] **Step 4: Create `db.py`**

Schema (both tables `CREATE TABLE IF NOT EXISTS`):
```sql
CREATE TABLE IF NOT EXISTS tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tool_id INTEGER NOT NULL REFERENCES tools(id),
    borrower_name TEXT NOT NULL,
    borrowed_at TEXT NOT NULL,
    returned_at TEXT,
    due_date TEXT NOT NULL
);
```

`get_tools`: LEFT JOIN loans on `loans.tool_id = tools.id AND loans.returned_at IS NULL`; compute `status` = "borrowed" if `loans.id IS NOT NULL` else "available"; `active_loan_id` = `loans.id`.

`create_loan`: insert with `borrowed_at = datetime.utcnow().isoformat()` and `due_date = (datetime.utcnow() + timedelta(days=7)).isoformat()`.

`return_loan`: `UPDATE loans SET returned_at = ? WHERE id = ?` using `datetime.utcnow().isoformat()`.

`get_overdue_loans`: `SELECT loans.*, tools.name AS tool_name FROM loans JOIN tools ON loans.tool_id = tools.id WHERE loans.returned_at IS NULL AND loans.due_date < datetime('now')`.

- [ ] **Step 5: Run DB tests to confirm they pass**

```bash
pytest tests/test_db.py -v
```
Expected: all PASS.

- [ ] **Step 6: Create `app.py`** (factory only, no routes yet)

```python
import os
from flask import Flask, g
from db import init_db, get_db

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
    return app

if __name__ == "__main__":
    create_app().run(debug=True)
```

- [ ] **Step 7: Create `tests/__init__.py`** (empty file)

- [ ] **Step 8: Create `tests/conftest.py`**

```python
import os, tempfile, pytest
from app import create_app

@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    application = create_app(db_path)
    application.config["TESTING"] = True
    yield application
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    return app.test_client()
```

- [ ] **Step 9: Run full suite to confirm still green**

```bash
pytest tests/ -v
```
Expected: all PASS.

- [ ] **Step 10: Commit**

```bash
git add requirements.txt db.py app.py tests/__init__.py tests/conftest.py tests/test_db.py
git commit -m "add project scaffold and DB layer with full test coverage

Claude-Session: https://claude.ai/code/session_01538epzRexUajNAGG7uMXfX"
```

---

### Task 2: Tool list route and template

**Files:**
- Modify: `app.py` — register `GET /` blueprint/route
- Create: `templates/base.html`
- Create: `templates/index.html`
- Create: `tests/test_routes.py`

**Interfaces:**
- Consumes: `db.get_tools(conn)` → rows with fields `id`, `name`, `description`, `category`, `status`, `active_loan_id`
- Produces: `GET /` → HTTP 200, renders `index.html`

- [ ] **Step 1: Create `tests/test_routes.py`** with tool-list tests

```python
from db import create_loan

def seed_tool(app, name="Drill", category="Power"):
    with app.app_context():
        conn = app._get_conn()
        conn.execute(
            "INSERT INTO tools (name, description, category) VALUES (?,?,?)",
            (name, "", category),
        )
        conn.commit()
        return conn.execute("SELECT id FROM tools WHERE name=?", (name,)).fetchone()["id"]

def test_index_ok(client):
    r = client.get("/")
    assert r.status_code == 200

def test_index_shows_tool_name(client, app):
    seed_tool(app, "Hammer")
    r = client.get("/")
    assert b"Hammer" in r.data

def test_index_available_badge(client, app):
    seed_tool(app, "Saw")
    r = client.get("/")
    assert b"available" in r.data.lower()

def test_index_borrowed_badge_after_loan(client, app):
    tid = seed_tool(app, "Wrench")
    with app.app_context():
        conn = app._get_conn()
        create_loan(conn, tid, "Alice")
    r = client.get("/")
    assert b"borrowed" in r.data.lower()

def test_index_borrow_link_for_available(client, app):
    tid = seed_tool(app, "Mallet")
    r = client.get("/")
    assert f"/borrow/{tid}".encode() in r.data

def test_index_return_form_for_borrowed(client, app):
    tid = seed_tool(app, "Chisel")
    with app.app_context():
        conn = app._get_conn()
        create_loan(conn, tid, "Bob")
    r = client.get("/")
    assert f"/return/{tid}".encode() in r.data
```

- [ ] **Step 2: Run to confirm they fail**

```bash
pytest tests/test_routes.py -v 2>&1 | head -20
```
Expected: 404s or import errors.

- [ ] **Step 3: Add `GET /` route to `app.py`**

Inside `create_app`, after the teardown, register:
```python
from flask import render_template
from db import get_tools

@app.route("/")
def index():
    return render_template("index.html", tools=get_conn())
```
(pass `tools=get_tools(get_conn())` — `get_conn` is defined in the same factory scope)

- [ ] **Step 4: Create `templates/base.html`**

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tool Library</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
  <nav>
    <a href="/" class="nav-brand">Tool Library</a>
    <a href="/overdue">Overdue</a>
  </nav>
  <main>
    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        {% for category, message in messages %}
          <div class="flash flash-{{ category }}">{{ message }}</div>
        {% endfor %}
      {% endif %}
    {% endwith %}
    {% block content %}{% endblock %}
  </main>
</body>
</html>
```

- [ ] **Step 5: Create `templates/index.html`**

Extends base. `{% block content %}` contains:
- `<h1>Tools</h1>`
- If tools is empty: `<p>No tools in the library yet.</p>`
- Else: a `<div class="tool-grid">` iterating tools, each `<div class="tool-card">` showing:
  - `<h2>{{ tool.name }}</h2>`
  - `<p class="category">{{ tool.category }}</p>`
  - `<span class="badge badge-{{ tool.status }}">{{ tool.status }}</span>`
  - If `tool.status == 'available'`: `<a href="/borrow/{{ tool.id }}" class="btn">Borrow</a>`
  - Else: `<form method="post" action="/return/{{ tool.id }}"><button type="submit" class="btn btn-return">Return</button></form>`

- [ ] **Step 6: Run tests**

```bash
pytest tests/test_routes.py -v
```
Expected: all PASS (borrow/return/overdue tests will error at collection unless those test functions are absent — they aren't yet, so only the index tests run).

- [ ] **Step 7: Commit**

```bash
git add app.py templates/base.html templates/index.html tests/test_routes.py
git commit -m "add tool list route and template

Claude-Session: https://claude.ai/code/session_01538epzRexUajNAGG7uMXfX"
```

---

### Task 3: Borrow route and template

**Files:**
- Modify: `app.py` — add `GET /borrow/<int:tool_id>` and `POST /borrow/<int:tool_id>`
- Create: `templates/borrow.html`

**Interfaces:**
- Consumes: `db.get_tool(conn, tool_id)`, `db.get_active_loan(conn, tool_id)`, `db.create_loan(conn, tool_id, borrower_name)`
- Produces:
  - `GET /borrow/<id>` → 200 with borrow form, or 302 to `/` if already borrowed or not found
  - `POST /borrow/<id>` → 302 to `/` on success; 200 re-render on blank name or already borrowed

- [ ] **Step 1: Add borrow tests to `tests/test_routes.py`**

```python
def test_borrow_get_available(client, app):
    tid = seed_tool(app, "Spade")
    r = client.get(f"/borrow/{tid}")
    assert r.status_code == 200
    assert b"Spade" in r.data

def test_borrow_get_missing_tool(client):
    r = client.get("/borrow/9999")
    assert r.status_code == 302

def test_borrow_get_already_borrowed_redirects(client, app):
    tid = seed_tool(app, "Hoe")
    with app.app_context():
        conn = app._get_conn()
        create_loan(conn, tid, "Alice")
    r = client.get(f"/borrow/{tid}")
    assert r.status_code == 302

def test_borrow_post_success(client, app):
    tid = seed_tool(app, "Rake")
    r = client.post(f"/borrow/{tid}", data={"borrower_name": "Bob"}, follow_redirects=True)
    assert r.status_code == 200
    assert b"borrowed" in r.data.lower()

def test_borrow_post_empty_name_rerenders(client, app):
    tid = seed_tool(app, "Mallet")
    r = client.post(f"/borrow/{tid}", data={"borrower_name": "   "})
    assert r.status_code == 200
    assert b"name" in r.data.lower()

def test_borrow_post_already_borrowed_shows_error(client, app):
    tid = seed_tool(app, "Bucket")
    with app.app_context():
        conn = app._get_conn()
        create_loan(conn, tid, "Carol")
    r = client.post(f"/borrow/{tid}", data={"borrower_name": "Dave"}, follow_redirects=True)
    assert r.status_code == 200
    assert b"already" in r.data.lower() or b"borrowed" in r.data.lower()
```

- [ ] **Step 2: Run to confirm they fail**

```bash
pytest tests/test_routes.py -k "borrow" -v 2>&1 | head -20
```
Expected: 404s.

- [ ] **Step 3: Add borrow routes to `app.py`**

```python
from flask import request, redirect, url_for, flash
from db import get_tool, get_active_loan, create_loan as db_create_loan

@app.route("/borrow/<int:tool_id>", methods=["GET", "POST"])
def borrow(tool_id):
    conn = get_conn()
    tool = get_tool(conn, tool_id)
    if tool is None:
        flash("Tool not found.", "error")
        return redirect(url_for("index"))
    if get_active_loan(conn, tool_id) is not None:
        flash("That tool is already borrowed.", "error")
        return redirect(url_for("index"))
    if request.method == "POST":
        name = request.form.get("borrower_name", "").strip()
        if not name:
            return render_template("borrow.html", tool=tool, error="Please enter your name.")
        db_create_loan(conn, tool_id, name)
        flash(f"You borrowed {tool['name']}. Please return it within 7 days.", "success")
        return redirect(url_for("index"))
    return render_template("borrow.html", tool=tool, error=None)
```

- [ ] **Step 4: Create `templates/borrow.html`**

Extends base. `{% block content %}`:
- `<h1>Borrow {{ tool.name }}</h1>`
- `<p class="category">{{ tool.category }}</p>`
- If `error`: `<p class="error">{{ error }}</p>`
- Form `method="post"`: label "Your name", text input `name="borrower_name"` `required`, submit "Borrow"
- Link back to `/`

- [ ] **Step 5: Run tests**

```bash
pytest tests/test_routes.py -k "borrow" -v
```
Expected: all PASS.

- [ ] **Step 6: Commit**

```bash
git add app.py templates/borrow.html tests/test_routes.py
git commit -m "add borrow route with name and double-borrow validation

Claude-Session: https://claude.ai/code/session_01538epzRexUajNAGG7uMXfX"
```

---

### Task 4: Return route

**Files:**
- Modify: `app.py` — add `POST /return/<int:tool_id>`

**Interfaces:**
- Consumes: `db.get_active_loan(conn, tool_id)`, `db.return_loan(conn, loan_id)`
- Produces: `POST /return/<tool_id>` → 302 to `/` in all cases

- [ ] **Step 1: Add return tests to `tests/test_routes.py`**

```python
def test_return_success(client, app):
    tid = seed_tool(app, "Trowel")
    with app.app_context():
        conn = app._get_conn()
        create_loan(conn, tid, "Eve")
    r = client.post(f"/return/{tid}", follow_redirects=True)
    assert r.status_code == 200
    assert b"available" in r.data.lower()

def test_return_no_active_loan_still_200(client, app):
    tid = seed_tool(app, "Fork")
    r = client.post(f"/return/{tid}", follow_redirects=True)
    assert r.status_code == 200

def test_return_missing_tool_still_200(client):
    r = client.post("/return/9999", follow_redirects=True)
    assert r.status_code == 200
```

- [ ] **Step 2: Run to confirm they fail**

```bash
pytest tests/test_routes.py -k "return" -v 2>&1 | head -20
```
Expected: 404s.

- [ ] **Step 3: Add `POST /return/<int:tool_id>` to `app.py`**

```python
from db import return_loan as db_return_loan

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
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_routes.py -k "return" -v
```
Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add app.py tests/test_routes.py
git commit -m "add return route

Claude-Session: https://claude.ai/code/session_01538epzRexUajNAGG7uMXfX"
```

---

### Task 5: Overdue route and template

**Files:**
- Modify: `app.py` — add `GET /overdue`
- Create: `templates/overdue.html`

**Interfaces:**
- Consumes: `db.get_overdue_loans(conn)` → rows with `id`, `tool_name`, `borrower_name`, `borrowed_at`, `due_date`
- Produces: `GET /overdue` → HTTP 200

- [ ] **Step 1: Add overdue tests to `tests/test_routes.py`**

```python
def test_overdue_page_ok(client):
    r = client.get("/overdue")
    assert r.status_code == 200

def test_overdue_empty_state(client):
    r = client.get("/overdue")
    assert b"overdue" in r.data.lower()

def test_overdue_shows_loan(client, app):
    from datetime import datetime, timedelta
    tid = seed_tool(app, "Shovel")
    with app.app_context():
        conn = app._get_conn()
        past = (datetime.utcnow() - timedelta(days=8)).isoformat()
        due = (datetime.utcnow() - timedelta(days=1)).isoformat()
        conn.execute(
            "INSERT INTO loans (tool_id, borrower_name, borrowed_at, due_date) VALUES (?,?,?,?)",
            (tid, "Frank", past, due),
        )
        conn.commit()
    r = client.get("/overdue")
    assert b"Frank" in r.data
    assert b"Shovel" in r.data
```

- [ ] **Step 2: Run to confirm they fail**

```bash
pytest tests/test_routes.py -k "overdue" -v 2>&1 | head -20
```
Expected: 404s.

- [ ] **Step 3: Add `GET /overdue` to `app.py`**

```python
from db import get_overdue_loans

@app.route("/overdue")
def overdue():
    return render_template("overdue.html", loans=get_overdue_loans(get_conn()))
```

- [ ] **Step 4: Create `templates/overdue.html`**

Extends base. `{% block content %}`:
- `<h1>Overdue Loans</h1>`
- If `loans` is empty: `<p>No overdue loans. Great work, neighbours!</p>`
- Else: `<table>` with `<thead>` row (Tool, Borrower, Borrowed On, Due Date, Days Overdue) and `<tbody>` iterating loans.
  - Compute days overdue in template: `{{ ((now - loan.due_date_parsed).days) }}` — pass `now=datetime.utcnow()` from route and `due_date_parsed` as `datetime.fromisoformat(loan['due_date'])`. Simplest: compute in route and pass a list of dicts with a `days_overdue` field added.

Revised step 3: in the `overdue` route, convert `get_overdue_loans(conn)` rows to dicts and add `days_overdue = max(0, (datetime.utcnow() - datetime.fromisoformat(loan['due_date'])).days)`. Pass that augmented list to the template.

- [ ] **Step 5: Run all tests**

```bash
pytest tests/ -v
```
Expected: all PASS.

- [ ] **Step 6: Commit**

```bash
git add app.py templates/overdue.html tests/test_routes.py
git commit -m "add overdue route and template

Claude-Session: https://claude.ai/code/session_01538epzRexUajNAGG7uMXfX"
```

---

### Task 6: Seed data, CSS, and smoke test

**Files:**
- Create: `seed.py`
- Create: `static/style.css`

**Interfaces:**
- `seed.py` is standalone: `python seed.py` connects to the DB at `DATABASE` env var or `library.db`, calls `init_db`, inserts tools only when `SELECT COUNT(*) FROM tools` returns 0.

- [ ] **Step 1: Create `seed.py`**

Insert these 20 tools (name, description, category):

| name | description | category |
|------|-------------|----------|
| Power Drill | Cordless 18V drill/driver | Power |
| Circular Saw | 7¼" blade, with guard | Power |
| Jigsaw | Variable speed, includes blades | Power |
| Angle Grinder | 4½" disc, 850W | Power |
| Random Orbital Sander | 125mm pad, with dust bag | Power |
| Hammer | 16oz claw hammer | Hand |
| Screwdriver Set | Flathead and Phillips, 6 piece | Hand |
| Hand Saw | General-purpose crosscut | Hand |
| Chisel Set | 4 sizes, with mallet | Hand |
| Mallet | Rubber, 450g | Hand |
| Spade | Full-length D-handle | Garden |
| Garden Fork | 4-tine, full-length | Garden |
| Trowel | Pointed, stainless steel | Garden |
| Rake | 12-tine lawn rake | Garden |
| Hoe | Dutch hoe, 150cm handle | Garden |
| Pruning Shears | Bypass, with safety lock | Garden |
| Spirit Level | 60cm, 3 vials | Measuring |
| Tape Measure | 8m self-locking | Measuring |
| Combination Square | 300mm, with spirit level | Measuring |
| Step Ladder | Aluminium, 6 steps, 150kg rated | Ladder |

- [ ] **Step 2: Create `static/style.css`**

Minimal, clean styles:

```css
*, *::before, *::after { box-sizing: border-box; }

body {
  font-family: system-ui, sans-serif;
  max-width: 960px;
  margin: 0 auto;
  padding: 1rem;
  color: #1a1a1a;
  background: #f8f8f6;
}

nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 0;
  border-bottom: 2px solid #e0e0d8;
  margin-bottom: 1.5rem;
}
nav a { text-decoration: none; color: #2c5f2e; font-weight: 600; }
nav .nav-brand { font-size: 1.25rem; }

h1 { margin-top: 0; }

.tool-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 1rem;
}

.tool-card {
  background: #fff;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.tool-card h2 { margin: 0; font-size: 1rem; }
.category { margin: 0; color: #666; font-size: 0.85rem; }

.badge {
  display: inline-block;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}
.badge-available { background: #d4edda; color: #155724; }
.badge-borrowed  { background: #fff3cd; color: #856404; }
.badge-overdue   { background: #f8d7da; color: #721c24; }

.btn {
  display: inline-block;
  padding: 0.4rem 0.9rem;
  border-radius: 5px;
  font-size: 0.9rem;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  border: none;
  background: #2c5f2e;
  color: #fff;
  margin-top: auto;
}
.btn:hover { background: #244e26; }
.btn-return { background: #6c757d; }
.btn-return:hover { background: #5a6268; }

.flash {
  padding: 0.75rem 1rem;
  border-radius: 5px;
  margin-bottom: 1rem;
  font-size: 0.95rem;
}
.flash-success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
.flash-error   { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }

form { margin: 0; }
label { display: block; margin-bottom: 0.4rem; font-weight: 500; }
input[type="text"] {
  width: 100%;
  padding: 0.5rem 0.75rem;
  border: 1px solid #ccc;
  border-radius: 5px;
  font-size: 1rem;
  margin-bottom: 0.75rem;
}
.error { color: #721c24; font-size: 0.9rem; margin: 0.25rem 0 0.5rem; }

table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; padding: 0.6rem 0.75rem; border-bottom: 1px solid #e0e0d8; }
th { background: #f0f0eb; font-weight: 600; }
tr:last-child td { border-bottom: none; }
```

- [ ] **Step 3: Run full test suite**

```bash
pytest tests/ -v
```
Expected: all PASS.

- [ ] **Step 4: Smoke-run the app**

```bash
cd /home/user/runs/b2/site
python seed.py
python app.py &
APP_PID=$!
sleep 1
curl -s http://localhost:5000/ | grep -ic "drill\|hammer\|spade"
kill $APP_PID
```
Expected: count >= 1 (tool names in HTML response).

- [ ] **Step 5: Final commit**

```bash
git add seed.py static/style.css
git commit -m "add seed data and CSS styling

Claude-Session: https://claude.ai/code/session_01538epzRexUajNAGG7uMXfX"
```

---

## Done

After Task 6, the site is fully functional:

```
python seed.py   # one-time: populates library.db with 20 tools
python app.py    # start the server at http://localhost:5000
```

Data persists in `library.db` between restarts. No accounts, no payment, no build tools.
