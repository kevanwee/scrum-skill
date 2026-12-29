import sqlite3
from datetime import datetime, timedelta

# Cache for :memory: connections so init_db and get_db share the same DB.
_memory_conn: dict = {}

_SCHEMA = """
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
    CREATE UNIQUE INDEX IF NOT EXISTS one_open_loan
        ON loans(tool_id) WHERE returned_at IS NULL;
"""


def init_db(db_path: str) -> None:
    """Create tables if they don't exist."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(_SCHEMA)
    conn.commit()
    if db_path == ":memory:":
        # Keep the connection alive so get_db can reach the same in-memory DB.
        _memory_conn[":memory:"] = conn
    else:
        conn.close()


def get_db(db_path: str) -> sqlite3.Connection:
    """Return a connection with row_factory set to sqlite3.Row."""
    if db_path == ":memory:" and ":memory:" in _memory_conn:
        return _memory_conn[":memory:"]
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def get_tools(conn) -> list:
    """All tools with computed status ('available'|'borrowed') and active_loan_id (int|None)."""
    rows = conn.execute("""
        SELECT tools.id, tools.name, tools.description, tools.category,
               loans.id AS loan_id
        FROM tools
        LEFT JOIN loans ON loans.tool_id = tools.id AND loans.returned_at IS NULL
    """).fetchall()

    result = []
    for row in rows:
        status = "borrowed" if row["loan_id"] is not None else "available"
        active_loan_id = row["loan_id"]
        result.append({
            "id": row["id"],
            "name": row["name"],
            "description": row["description"],
            "category": row["category"],
            "status": status,
            "active_loan_id": active_loan_id,
        })
    return result


def get_tool(conn, tool_id: int):
    """Return a single tool Row or None if not found."""
    return conn.execute(
        "SELECT * FROM tools WHERE id = ?", (tool_id,)
    ).fetchone()


def get_active_loan(conn, tool_id: int):
    """Return the open loan for a tool (returned_at IS NULL), or None."""
    return conn.execute(
        "SELECT * FROM loans WHERE tool_id = ? AND returned_at IS NULL",
        (tool_id,),
    ).fetchone()


def create_loan(conn, tool_id: int, borrower_name: str) -> None:
    """Insert a new loan with borrowed_at=now and due_date=now+7days."""
    now = datetime.utcnow()
    due = (now + timedelta(days=7)).isoformat()
    now = now.isoformat()
    conn.execute(
        "INSERT INTO loans (tool_id, borrower_name, borrowed_at, due_date) VALUES (?, ?, ?, ?)",
        (tool_id, borrower_name, now, due),
    )
    conn.commit()


def return_loan(conn, loan_id: int) -> None:
    """Mark a loan returned by setting returned_at=now."""
    now = datetime.utcnow().isoformat()
    conn.execute(
        "UPDATE loans SET returned_at = ? WHERE id = ?",
        (now, loan_id),
    )
    conn.commit()


def get_overdue_loans(conn) -> list:
    """Open loans where due_date <= now, joined with tools.name as tool_name."""
    now = datetime.utcnow().isoformat()
    return conn.execute("""
        SELECT loans.*, tools.name AS tool_name
        FROM loans
        JOIN tools ON loans.tool_id = tools.id
        WHERE loans.returned_at IS NULL AND loans.due_date <= ?
    """, (now,)).fetchall()
