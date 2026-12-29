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

def test_overdue_loan_just_expired():
    """A loan whose due_date is 1 second in the past must appear in overdue."""
    conn = fresh()
    conn.execute("INSERT INTO tools (name, description, category) VALUES ('Bucket','','Garden')")
    conn.commit()
    tool_id = conn.execute("SELECT id FROM tools").fetchone()["id"]
    past = (datetime.utcnow() - timedelta(seconds=1)).isoformat()
    due = (datetime.utcnow() - timedelta(seconds=1)).isoformat()
    conn.execute(
        "INSERT INTO loans (tool_id, borrower_name, borrowed_at, due_date) VALUES (?,?,?,?)",
        (tool_id, "Grace", past, due),
    )
    conn.commit()
    overdue = get_overdue_loans(conn)
    assert len(overdue) == 1
    assert overdue[0]["borrower_name"] == "Grace"
