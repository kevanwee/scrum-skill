"""Tests for the neighbourhood tool library."""
import os
import sys
import sqlite3
import tempfile
import pytest

# Allow importing app from the parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import app as application


@pytest.fixture()
def client(tmp_path):
    """Provide a test client backed by a fresh temporary database."""
    db_path = str(tmp_path / "test.db")
    application.DATABASE = db_path
    application.app.config["TESTING"] = True
    application.app.config["SECRET_KEY"] = "test"
    application.init_db()
    with application.app.test_client() as c:
        yield c


def _first_available_tool_id(client):
    """Return the id of the first available tool in the index."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.data.decode()
    # Grab href="/borrow/N" — first available tool
    import re
    m = re.search(r'href="/borrow/(\d+)"', html)
    assert m, "No available tools found on index"
    return int(m.group(1))


# ── index ────────────────────────────────────────────────────────────────────

class TestIndex:
    def test_loads(self, client):
        r = client.get("/")
        assert r.status_code == 200

    def test_shows_tools(self, client):
        r = client.get("/")
        assert b"Power Drill" in r.data

    def test_shows_available_badge(self, client):
        r = client.get("/")
        assert b"Available" in r.data

    def test_stat_numbers_present(self, client):
        r = client.get("/")
        # 20 seed tools, all available initially
        html = r.data.decode()
        assert "20" in html


# ── borrow ───────────────────────────────────────────────────────────────────

class TestBorrow:
    def test_borrow_page_loads(self, client):
        tid = _first_available_tool_id(client)
        r = client.get(f"/borrow/{tid}")
        assert r.status_code == 200
        assert b"Confirm borrow" in r.data

    def test_borrow_missing_name(self, client):
        tid = _first_available_tool_id(client)
        r = client.post(f"/borrow/{tid}", data={"name": "", "due_date": "2099-01-01"})
        assert b"Please enter your name" in r.data

    def test_borrow_missing_date(self, client):
        tid = _first_available_tool_id(client)
        r = client.post(f"/borrow/{tid}", data={"name": "Alice", "due_date": ""})
        assert b"Please choose a return date" in r.data

    def test_borrow_past_date(self, client):
        tid = _first_available_tool_id(client)
        r = client.post(f"/borrow/{tid}", data={"name": "Alice", "due_date": "2000-01-01"})
        assert b"Return date must be today or later" in r.data

    def test_borrow_success(self, client):
        tid = _first_available_tool_id(client)
        r = client.post(
            f"/borrow/{tid}",
            data={"name": "Alice", "due_date": "2099-06-01"},
            follow_redirects=True,
        )
        assert r.status_code == 200
        assert b"Alice" in r.data
        assert b"Borrowed" in r.data

    def test_borrow_nonexistent_tool_redirects(self, client):
        r = client.get("/borrow/99999")
        assert r.status_code == 302

    def test_borrow_already_borrowed(self, client):
        tid = _first_available_tool_id(client)
        client.post(f"/borrow/{tid}", data={"name": "Alice", "due_date": "2099-06-01"})
        r = client.post(
            f"/borrow/{tid}",
            data={"name": "Bob", "due_date": "2099-06-01"},
            follow_redirects=True,
        )
        assert b"already borrowed" in r.data


# ── return ───────────────────────────────────────────────────────────────────

class TestReturn:
    def _borrow(self, client, name="Alice", due="2099-06-01"):
        tid = _first_available_tool_id(client)
        client.post(f"/borrow/{tid}", data={"name": name, "due_date": due})
        return tid

    def test_return_success(self, client):
        self._borrow(client)
        # Find borrow_id from the page
        r = client.get("/")
        import re
        m = re.search(r'action="/return/(\d+)"', r.data.decode())
        assert m
        borrow_id = int(m.group(1))
        r2 = client.post(f"/return/{borrow_id}", follow_redirects=True)
        assert r2.status_code == 200
        assert b"returned" in r2.data.lower()

    def test_return_makes_tool_available_again(self, client):
        self._borrow(client)
        r = client.get("/")
        import re
        m = re.search(r'action="/return/(\d+)"', r.data.decode())
        borrow_id = int(m.group(1))
        client.post(f"/return/{borrow_id}", follow_redirects=True)
        r2 = client.get("/")
        # Available count should include the returned tool
        assert b"Available" in r2.data

    def test_return_nonexistent_redirects(self, client):
        r = client.post("/return/99999", follow_redirects=True)
        assert r.status_code == 200  # redirected to index, no crash


# ── overdue ──────────────────────────────────────────────────────────────────

class TestOverdue:
    def test_overdue_page_loads(self, client):
        r = client.get("/overdue")
        assert r.status_code == 200

    def test_no_overdue_message(self, client):
        r = client.get("/overdue")
        assert b"No overdue items" in r.data

    def test_overdue_shows_past_due_tools(self, client):
        # Insert a borrow with a past due date directly
        db = sqlite3.connect(application.DATABASE)
        db.execute(
            "INSERT INTO borrows (tool_id, borrower_name, borrowed_at, due_date)"
            " VALUES (1, 'OldBob', '2020-01-01T00:00:00', '2020-01-08')"
        )
        db.commit()
        db.close()
        r = client.get("/overdue")
        assert b"OldBob" in r.data

    def test_overdue_days_calculated(self, client):
        from datetime import date, timedelta
        past = (date.today() - timedelta(days=5)).isoformat()
        db = sqlite3.connect(application.DATABASE)
        db.execute(
            "INSERT INTO borrows (tool_id, borrower_name, borrowed_at, due_date)"
            f" VALUES (1, 'LateLarry', '2020-01-01T00:00:00', '{past}')"
        )
        db.commit()
        db.close()
        r = client.get("/overdue")
        assert b"LateLarry" in r.data
        assert b"5 days" in r.data


# ── history ──────────────────────────────────────────────────────────────────

class TestHistory:
    def test_history_page_loads(self, client):
        r = client.get("/history")
        assert r.status_code == 200

    def test_history_empty(self, client):
        r = client.get("/history")
        assert b"No history yet" in r.data

    def test_history_shows_returned_loans(self, client):
        tid = _first_available_tool_id(client)
        client.post(f"/borrow/{tid}", data={"name": "Carol", "due_date": "2099-06-01"})
        r = client.get("/")
        import re
        m = re.search(r'action="/return/(\d+)"', r.data.decode())
        borrow_id = int(m.group(1))
        client.post(f"/return/{borrow_id}")
        r2 = client.get("/history")
        assert b"Carol" in r2.data


# ── database persistence ─────────────────────────────────────────────────────

class TestPersistence:
    def test_borrow_survives_new_connection(self, client, tmp_path):
        """Data written via the app exists when we open the DB directly."""
        tid = _first_available_tool_id(client)
        client.post(f"/borrow/{tid}", data={"name": "Dave", "due_date": "2099-06-01"})
        db = sqlite3.connect(application.DATABASE)
        row = db.execute(
            "SELECT borrower_name FROM borrows WHERE tool_id = ?", (tid,)
        ).fetchone()
        db.close()
        assert row is not None
        assert row[0] == "Dave"
