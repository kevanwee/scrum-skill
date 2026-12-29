import pytest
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
    r = client.post(f"/borrow/{tid}", data={"borrower_name": "Dave"})
    assert r.status_code == 200
    assert b"already" in r.data.lower() or b"borrowed" in r.data.lower()
    assert b"borrow" in r.data.lower()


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


def test_borrow_post_concurrent_double_borrow(client, app):
    """DB constraint must reject a second open loan even without the route check."""
    import sqlite3 as sq
    tid = seed_tool(app, "Pitchfork")
    with app.app_context():
        conn = app._get_conn()
        create_loan(conn, tid, "Hana")  # first loan directly in DB, bypassing route
        with pytest.raises(sq.IntegrityError):
            create_loan(conn, tid, "Ivan")  # second loan must fail at DB level
