import sqlite3
import os
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'ntl-s3cr3t-k3y'

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'library.db')


def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS tools (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Available'
        )
    ''')
    db.execute('''
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tool_id INTEGER NOT NULL,
            borrower_name TEXT NOT NULL,
            borrowed_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            returned_date TEXT,
            FOREIGN KEY (tool_id) REFERENCES tools(id)
        )
    ''')
    db.commit()
    db.close()


def load_index_data():
    db = get_db()
    tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()
    loans = {}
    for tool in tools:
        if tool['status'] == 'On loan':
            loan = db.execute(
                'SELECT * FROM loans WHERE tool_id = ? AND returned_date IS NULL ORDER BY id DESC LIMIT 1',
                (tool['id'],)
            ).fetchone()
            if loan:
                due = date.fromisoformat(loan['due_date'])
                loans[tool['id']] = {
                    'borrower_name': loan['borrower_name'],
                    'due_date_str': due.strftime('%a %-d %b'),
                }
    db.close()
    return tools, loans


@app.route('/')
def index():
    tools, loans = load_index_data()
    return render_template('index.html', tools=tools, loans=loans,
                           active_borrow_tool_id=None, borrow_error=None)


@app.route('/borrow/<int:tool_id>', methods=['POST'])
def borrow(tool_id):
    name = request.form.get('borrower_name', '').strip()

    if not name:
        tools, loans = load_index_data()
        return render_template('index.html', tools=tools, loans=loans,
                               borrow_error='Please enter your name',
                               active_borrow_tool_id=tool_id)

    if len(name) > 100:
        tools, loans = load_index_data()
        return render_template('index.html', tools=tools, loans=loans,
                               borrow_error='Name must be 100 characters or fewer',
                               active_borrow_tool_id=tool_id)

    today = date.today()
    due = today + timedelta(days=14)

    db = sqlite3.connect(DB_PATH, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.execute('BEGIN IMMEDIATE')
        tool = db.execute('SELECT status FROM tools WHERE id = ?', (tool_id,)).fetchone()
        if not tool or tool['status'] != 'Available':
            db.execute('ROLLBACK')
            db.close()
            flash('Someone just borrowed this tool \u2014 please choose another.')
            return redirect(url_for('index'))
        db.execute('UPDATE tools SET status = ? WHERE id = ?', ('On loan', tool_id))
        db.execute(
            'INSERT INTO loans (tool_id, borrower_name, borrowed_date, due_date) VALUES (?, ?, ?, ?)',
            (tool_id, name, today.isoformat(), due.isoformat())
        )
        db.execute('COMMIT')
    except Exception:
        try:
            db.execute('ROLLBACK')
        except Exception:
            pass
        db.close()
        flash('Someone just borrowed this tool \u2014 please choose another.')
        return redirect(url_for('index'))

    db.close()
    return redirect(url_for('index'))


@app.route('/return/<int:tool_id>', methods=['POST'])
def return_tool(tool_id):
    db = sqlite3.connect(DB_PATH, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.execute('BEGIN IMMEDIATE')
        tool = db.execute('SELECT * FROM tools WHERE id = ?', (tool_id,)).fetchone()
        if not tool or tool['status'] != 'On loan':
            db.execute('ROLLBACK')
            db.close()
            flash('This tool has already been returned')
            return redirect(url_for('index'))
        today = date.today().isoformat()
        db.execute('UPDATE tools SET status = ? WHERE id = ?', ('Available', tool_id))
        db.execute(
            'UPDATE loans SET returned_date = ? WHERE tool_id = ? AND returned_date IS NULL',
            (today, tool_id)
        )
        db.execute('COMMIT')
    except Exception:
        try:
            db.execute('ROLLBACK')
        except Exception:
            pass
        db.close()
        flash('This tool has already been returned')
        return redirect(url_for('index'))

    db.close()
    return redirect(url_for('index'))


@app.route('/overdue')
def overdue():
    today = date.today()
    db = get_db()
    rows = db.execute(
        '''
        SELECT t.name AS tool_name,
               l.borrower_name,
               l.due_date
          FROM loans l
          JOIN tools t ON t.id = l.tool_id
         WHERE l.returned_date IS NULL
           AND l.due_date < ?
         ORDER BY l.due_date ASC
        ''',
        (today.isoformat(),)
    ).fetchall()
    db.close()

    overdue_loans = []
    for row in rows:
        due = date.fromisoformat(row['due_date'])
        days_overdue = (today - due).days
        overdue_loans.append({
            'tool_name': row['tool_name'],
            'borrower_name': row['borrower_name'],
            'due_date_str': due.strftime('%a %-d %b'),
            'days_overdue': days_overdue,
        })

    return render_template('overdue.html', overdue_loans=overdue_loans)


@app.route('/manage')
def manage():
    db = get_db()
    tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()
    db.close()
    return render_template('manage.html', tools=tools)


@app.route('/manage/edit/<int:tool_id>')
def manage_edit_get(tool_id):
    db = get_db()
    tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()
    db.close()
    return render_template('manage.html', tools=tools, edit_id=tool_id)


@app.route('/manage/add', methods=['POST'])
def manage_add():
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()

    if not name:
        db = get_db()
        tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()
        db.close()
        return render_template('manage.html', tools=tools, add_error='Tool name is required')

    if len(name) > 80:
        db = get_db()
        tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()
        db.close()
        return render_template('manage.html', tools=tools,
                               add_error='Tool name must be 80 characters or fewer')

    if len(description) > 200:
        db = get_db()
        tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()
        db.close()
        return render_template('manage.html', tools=tools,
                               add_error='Description must be 200 characters or fewer')

    db = get_db()
    db.execute('INSERT INTO tools (name, description) VALUES (?, ?)', (name, description))
    db.commit()
    db.close()
    return redirect(url_for('manage'))


@app.route('/manage/edit/<int:tool_id>', methods=['POST'])
def manage_edit(tool_id):
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()

    db = get_db()
    tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()

    if not name:
        db.close()
        return render_template('manage.html', tools=tools,
                               edit_error='Tool name is required', edit_id=tool_id)

    if len(name) > 80:
        db.close()
        return render_template('manage.html', tools=tools,
                               edit_error='Tool name must be 80 characters or fewer',
                               edit_id=tool_id)

    if len(description) > 200:
        db.close()
        return render_template('manage.html', tools=tools,
                               edit_error='Description must be 200 characters or fewer',
                               edit_id=tool_id)

    db.execute('UPDATE tools SET name = ?, description = ? WHERE id = ?',
               (name, description, tool_id))
    db.commit()
    db.close()
    return redirect(url_for('manage'))


@app.route('/manage/remove/<int:tool_id>', methods=['POST'])
def manage_remove(tool_id):
    db = get_db()
    tool = db.execute('SELECT * FROM tools WHERE id = ?', (tool_id,)).fetchone()

    if not tool:
        db.close()
        return redirect(url_for('manage'))

    if tool['status'] == 'On loan':
        tools = db.execute('SELECT * FROM tools ORDER BY id').fetchall()
        db.close()
        return render_template('manage.html', tools=tools,
                               remove_error='Cannot remove \u2014 currently on loan')

    db.execute('DELETE FROM loans WHERE tool_id = ?', (tool_id,))
    db.execute('DELETE FROM tools WHERE id = ?', (tool_id,))
    db.commit()
    db.close()
    return redirect(url_for('manage'))


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=False)
