import os
import tempfile
import sqlite3
import html
import pytest
from datetime import date


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    from app import create_app, init_db
    a = create_app({"DATABASE": db_path, "TESTING": True})
    with a.app_context():
        init_db(a)
    yield a
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def empty_app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    from app import create_app, init_db
    a = create_app({"DATABASE": db_path, "TESTING": True})
    with a.app_context():
        init_db(a, seed=False)
    yield a
    os.unlink(db_path)


@pytest.fixture
def empty_client(empty_app):
    return empty_app.test_client()


# US-1 criterion 1: home page lists tools with name and status
def test_home_lists_tools_with_status(client):
    response = client.get("/")
    assert response.status_code == 200
    text = response.data.decode()
    assert "Hammer" in text
    assert "Available" in text


# US-1 criterion 2: available tool shows Borrow button
def test_home_available_tool_shows_borrow_button(client):
    response = client.get("/")
    text = response.data.decode()
    assert "Borrow" in text


# US-1 criterion 2: borrowed tool shows Return button (tested via borrow flow)
def test_home_borrowed_tool_shows_return_button(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Alice', borrowed_at='2024-06-01' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.get("/")
    text = response.data.decode()
    assert "Return" in text
    assert "Borrowed by Alice since 2024-06-01" in text


# US-1 criterion 3: empty catalogue shows message
def test_home_empty_catalogue(empty_client):
    response = empty_client.get("/")
    assert response.status_code == 200
    assert "No tools in the library yet." in response.data.decode()


# US-1 criterion 4: page title is Neighbourhood Tool Library
def test_home_page_title(client):
    text = client.get("/").data.decode()
    assert "Neighbourhood Tool Library" in text


# US-1 criterion 5: seed tools are present on first run
def test_home_seed_tools_all_present(client):
    text = client.get("/").data.decode()
    for name in ["Hammer", "Drill", "Ladder", "Lawnmower", "Wheelbarrow"]:
        assert name in text


# US-1 criterion 6: data persists — verify db file holds rows between connections
def test_data_persists_across_connections(app):
    db = sqlite3.connect(app.config["DATABASE"])
    rows = db.execute("SELECT name FROM tools").fetchall()
    db.close()
    assert len(rows) == 5


# US-1 criterion 7: requirements.txt exists and lists flask and pytest
def test_requirements_txt_exists_with_dependencies():
    req = os.path.join(os.path.dirname(__file__), "..", "requirements.txt")
    assert os.path.isfile(req), "requirements.txt not found"
    content = open(req).read().lower()
    assert "flask" in content
    assert "pytest" in content


# US-2 criterion 1: borrow page shows a form with borrower_name input
def test_borrow_page_shows_name_form(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.close()
    response = client.get(f"/borrow/{tool_id}")
    assert response.status_code == 200
    text = response.data.decode()
    assert "borrower_name" in text


# US-2 criterion 2: successful borrow marks tool and redirects to home
def test_borrow_success_marks_tool_and_redirects(client, app):
    app.config["TODAY_FN"] = lambda: date(2024, 6, 15)
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.close()
    response = client.post(f"/borrow/{tool_id}", data={"borrower_name": "Alice"}, follow_redirects=False)
    assert response.status_code == 302
    home = client.get("/")
    assert "Borrowed by Alice since 2024-06-15" in home.data.decode()


# US-2 criterion 3: empty name is rejected with message
def test_borrow_empty_name_rejected(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Ladder'").fetchone()[0]
        db.close()
    response = client.post(f"/borrow/{tool_id}", data={"borrower_name": ""})
    text = response.data.decode()
    assert "Enter a name of up to 60 characters" in text
    db = sqlite3.connect(app.config["DATABASE"])
    row = db.execute("SELECT borrower_name FROM tools WHERE name='Ladder'").fetchone()
    db.close()
    assert row[0] is None


# US-2 criterion 3: name longer than 60 characters is rejected with message
def test_borrow_long_name_rejected(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Lawnmower'").fetchone()[0]
        db.close()
    long_name = "A" * 61
    response = client.post(f"/borrow/{tool_id}", data={"borrower_name": long_name})
    text = response.data.decode()
    assert "Enter a name of up to 60 characters" in text
    db = sqlite3.connect(app.config["DATABASE"])
    row = db.execute("SELECT borrower_name FROM tools WHERE name='Lawnmower'").fetchone()
    db.close()
    assert row[0] is None


# US-2 criterion 4: borrowing an already-borrowed tool shows the right message
def test_borrow_already_borrowed_tool(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Wheelbarrow'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Carol', borrowed_at='2024-06-10' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.post(f"/borrow/{tool_id}", data={"borrower_name": "Dave"})
    text = response.data.decode()
    assert "That tool was just borrowed by Carol" in text
    db = sqlite3.connect(app.config["DATABASE"])
    row = db.execute("SELECT borrower_name FROM tools WHERE name='Wheelbarrow'").fetchone()
    db.close()
    assert row[0] == "Carol"


# US-2 criterion 5: after borrow, Return button is shown for that tool
def test_borrow_success_shows_return_button(client, app):
    app.config["TODAY_FN"] = lambda: date(2024, 6, 15)
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Drill'").fetchone()[0]
        db.close()
    client.post(f"/borrow/{tool_id}", data={"borrower_name": "Eve"}, follow_redirects=True)
    home = client.get("/")
    text = home.data.decode()
    assert "Borrowed by Eve since 2024-06-15" in text
    assert "Return" in text


# US-3 criterion 1,2: successful return marks tool available and redirects to home
def test_return_borrowed_tool_marks_available_and_redirects(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Bob', borrowed_at='2024-06-01' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.post(f"/return/{tool_id}", follow_redirects=False)
    assert response.status_code == 302
    home = client.get("/")
    text = home.data.decode()
    assert "Available" in text
    assert "Bob" not in text
    assert "2024-06-01" not in text


# US-3 criterion 3,4: returning an already-available tool does nothing harmful
def test_return_already_available_tool_does_nothing_harmful(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Drill'").fetchone()[0]
        db.close()
    response = client.post(f"/return/{tool_id}", follow_redirects=False)
    assert response.status_code == 302
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        row = db.execute("SELECT borrower_name FROM tools WHERE name='Drill'").fetchone()
        db.close()
    assert row[0] is None


# US-4 criterion 1,2,5: tool borrowed 8 days ago appears in overdue section with days overdue
def test_overdue_tool_appears_in_overdue_section(client, app):
    app.config["TODAY_FN"] = lambda: date(2024, 6, 20)
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Ana', borrowed_at='2024-06-12' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.get("/")
    text = response.data.decode()
    assert "Overdue" in text
    assert "Ana" in text
    assert "1 day overdue" in text


# US-4 criterion 2: overdue section shows borrower name and days overdue (3 days)
def test_overdue_section_shows_borrower_and_days(client, app):
    app.config["TODAY_FN"] = lambda: date(2024, 6, 20)
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Ladder'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Carol', borrowed_at='2024-06-10' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.get("/")
    text = response.data.decode()
    assert "Ladder" in text
    assert "Carol" in text
    assert "3 days overdue" in text


# US-4 criterion 3,5: tool borrowed today does not appear in overdue section
def test_tool_borrowed_today_not_overdue(client, app):
    app.config["TODAY_FN"] = lambda: date(2024, 6, 20)
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Bob', borrowed_at='2024-06-20' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.get("/")
    text = response.data.decode()
    assert "Hammer \u2014 borrowed by Bob" not in text
    assert "days overdue" not in text


# US-4 criterion 3: overdue section does not appear when nothing is overdue
def test_overdue_section_absent_when_nothing_overdue(client):
    response = client.get("/")
    text = response.data.decode()
    assert "days overdue" not in text


# US-4 criterion 4: overdue tool has (overdue) badge in the main catalogue list
def test_overdue_badge_in_catalogue(client, app):
    app.config["TODAY_FN"] = lambda: date(2024, 6, 20)
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Lawnmower'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Dan', borrowed_at='2024-06-10' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.get("/")
    text = response.data.decode()
    assert "(overdue)" in text


# US-5 criterion 1: footer on home page has link to /manage
def test_manage_link_in_footer(client):
    text = client.get("/").data.decode()
    assert "/manage" in text
    assert "Manage tools" in text


# US-5 criterion 2: /manage shows a form with Tool name field and Add tool button
def test_manage_page_shows_add_form(client):
    response = client.get("/manage")
    assert response.status_code == 200
    text = response.data.decode()
    assert "tool_name" in text
    assert "Add tool" in text


# US-5 criterion 2: adding a new tool via /manage adds it to the catalogue
def test_manage_add_new_tool(client):
    response = client.post("/manage", data={"tool_name": "Shovel"}, follow_redirects=True)
    assert response.status_code == 200
    text = response.data.decode()
    assert "Shovel" in text


# US-5 criterion 3: blank name is rejected with message and nothing is added
def test_manage_blank_name_rejected(client):
    response = client.post("/manage", data={"tool_name": ""})
    text = response.data.decode()
    assert "Enter a tool name of up to 60 characters" in text
    response2 = client.get("/manage")
    assert response2.status_code == 200


# US-5 criterion 3: name over 60 characters is rejected with message
def test_manage_long_name_rejected(client):
    long_name = "X" * 61
    response = client.post("/manage", data={"tool_name": long_name})
    text = response.data.decode()
    assert "Enter a tool name of up to 60 characters" in text


# US-5 criterion 4: duplicate name (case-insensitive) is rejected with message
def test_manage_duplicate_name_rejected(client):
    response = client.post("/manage", data={"tool_name": "hammer"})
    text = html.unescape(response.data.decode())
    assert "A tool called 'hammer' already exists" in text


# US-5 criterion 5: Remove button on /manage removes an available tool
def test_manage_remove_available_tool(empty_client, empty_app):
    with empty_app.app_context():
        db = sqlite3.connect(empty_app.config["DATABASE"])
        db.execute("INSERT INTO tools (name) VALUES ('Saw')")
        db.commit()
        tool_id = db.execute("SELECT id FROM tools WHERE name='Saw'").fetchone()[0]
        db.close()
    response = empty_client.post(f"/manage/remove/{tool_id}", follow_redirects=True)
    assert response.status_code == 200
    text = response.data.decode()
    assert "Saw" not in text


# US-5 criterion 6: borrowed tool has a Remove button on /manage
def test_manage_borrowed_tool_shows_remove_button(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Alice', borrowed_at='2024-06-01' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    text = client.get("/manage").data.decode()
    assert f"/manage/remove/{tool_id}" in text
    assert "Remove" in text


# US-5 criterion 6: attempt to remove a borrowed tool shows message and tool stays
def test_manage_remove_borrowed_tool_refused(client, app):
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        tool_id = db.execute("SELECT id FROM tools WHERE name='Hammer'").fetchone()[0]
        db.execute("UPDATE tools SET borrower_name='Alice', borrowed_at='2024-06-01' WHERE id=?", (tool_id,))
        db.commit()
        db.close()
    response = client.post(f"/manage/remove/{tool_id}", follow_redirects=True)
    text = response.data.decode()
    assert "Cannot remove a borrowed tool" in text
    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        row = db.execute("SELECT name FROM tools WHERE id=?", (tool_id,)).fetchone()
        db.close()
    assert row is not None
    assert row[0] == "Hammer"
