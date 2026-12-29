"""Tests for the tool library app."""
import os, tempfile, pytest
import sys
sys.path.insert(0, os.path.dirname(__file__))

import app as _app_module
from app import app, init_db


@pytest.fixture()
def client(tmp_path):
    db_file = str(tmp_path / "test.db")
    _app_module.DB_PATH = db_file
    init_db()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False
    with app.test_client() as c:
        yield c


# ── Home page ─────────────────────────────────────────────────────────────────

def test_home_loads(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Available" in r.data


def test_home_shows_seeded_tools(client):
    r = client.get("/")
    assert b"Electric Drill" in r.data


# ── Borrow flow ───────────────────────────────────────────────────────────────

def test_borrow_page_loads(client):
    r = client.get("/borrow/1")
    assert r.status_code == 200
    assert b"Borrow" in r.data


def test_borrow_requires_name(client):
    r = client.post("/borrow/1", data={"borrower": "", "days": "7"})
    assert r.status_code == 200          # stays on form
    assert b"enter your name" in r.data.lower() or b"Please enter" in r.data


def test_borrow_success(client):
    r = client.post("/borrow/1", data={"borrower": "Alice", "days": "7"},
                    follow_redirects=True)
    assert r.status_code == 200
    assert b"Alice" in r.data


def test_borrow_removes_from_available(client):
    # Borrow tool 1
    client.post("/borrow/1", data={"borrower": "Bob", "days": "7"},
                follow_redirects=True)
    r = client.get("/")
    # Tool 1 (Electric Drill) should no longer have a Borrow link in available grid
    # It should appear in the On Loan table instead
    assert b"Bob" in r.data


def test_cannot_borrow_same_tool_twice(client):
    client.post("/borrow/1", data={"borrower": "Alice", "days": "7"},
                follow_redirects=True)
    r = client.post("/borrow/1", data={"borrower": "Bob", "days": "7"},
                    follow_redirects=True)
    assert b"already on loan" in r.data.lower()


def test_borrow_nonexistent_tool(client):
    r = client.get("/borrow/9999", follow_redirects=True)
    assert b"not found" in r.data.lower()


# ── Return flow ───────────────────────────────────────────────────────────────

def test_return_tool(client):
    client.post("/borrow/1", data={"borrower": "Carol", "days": "7"},
                follow_redirects=True)
    # get loan id from db
    import sqlite3
    db = sqlite3.connect(_app_module.DB_PATH)
    loan_id = db.execute("SELECT id FROM loans ORDER BY id DESC LIMIT 1").fetchone()[0]
    db.close()

    r = client.post(f"/return/{loan_id}", follow_redirects=True)
    assert r.status_code == 200
    assert b"returned" in r.data.lower()


def test_return_makes_tool_available(client):
    client.post("/borrow/1", data={"borrower": "Dan", "days": "7"},
                follow_redirects=True)
    import sqlite3
    db = sqlite3.connect(_app_module.DB_PATH)
    loan_id = db.execute("SELECT id FROM loans ORDER BY id DESC LIMIT 1").fetchone()[0]
    db.close()

    client.post(f"/return/{loan_id}", follow_redirects=True)
    r = client.get("/")
    # electric drill borrow link should be back
    assert b"Electric Drill" in r.data


def test_return_nonexistent_loan(client):
    r = client.post("/return/9999", follow_redirects=True)
    assert b"not found" in r.data.lower()


# ── History ───────────────────────────────────────────────────────────────────

def test_history_page_loads(client):
    r = client.get("/history")
    assert r.status_code == 200


def test_history_shows_returned(client):
    client.post("/borrow/2", data={"borrower": "Eve", "days": "7"},
                follow_redirects=True)
    import sqlite3
    db = sqlite3.connect(_app_module.DB_PATH)
    loan_id = db.execute("SELECT id FROM loans ORDER BY id DESC LIMIT 1").fetchone()[0]
    db.close()
    client.post(f"/return/{loan_id}", follow_redirects=True)

    r = client.get("/history")
    assert b"Eve" in r.data
    assert b"Returned" in r.data


# ── Overdue detection ─────────────────────────────────────────────────────────

def test_overdue_flagged(client):
    import sqlite3
    db = sqlite3.connect(_app_module.DB_PATH)
    # Insert a loan with due date in the past
    db.execute(
        "INSERT INTO loans (tool_id, borrower, borrowed_on, due_on) VALUES (3,'Frank','2024-01-01','2024-01-08')"
    )
    db.commit()
    db.close()

    r = client.get("/")
    assert b"Overdue" in r.data


# ── Manage tools ──────────────────────────────────────────────────────────────

def test_manage_page_loads(client):
    r = client.get("/manage")
    assert r.status_code == 200


def test_add_tool(client):
    r = client.post("/manage",
                    data={"action": "add", "name": "Paint Sprayer",
                          "description": "HVLP", "category": "Painting"},
                    follow_redirects=True)
    assert r.status_code == 200
    assert b"Paint Sprayer" in r.data


def test_delete_tool(client):
    # Add a tool then delete it
    client.post("/manage",
                data={"action": "add", "name": "Temp Tool", "category": "Test"},
                follow_redirects=True)
    import sqlite3
    db = sqlite3.connect(_app_module.DB_PATH)
    tid = db.execute("SELECT id FROM tools WHERE name='Temp Tool'").fetchone()[0]
    db.close()

    r = client.post("/manage", data={"action": "delete", "tool_id": tid},
                    follow_redirects=True)
    assert b"Temp Tool" not in r.data


def test_cannot_delete_loaned_tool(client):
    client.post("/borrow/4", data={"borrower": "Grace", "days": "7"},
                follow_redirects=True)
    r = client.post("/manage", data={"action": "delete", "tool_id": "4"},
                    follow_redirects=True)
    assert b"on loan" in r.data.lower()
