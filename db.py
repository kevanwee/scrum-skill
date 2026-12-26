import sqlite3
import os
import random
import string
from datetime import date, timedelta, datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'clinic.db')

DAY_NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
               'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS lawyers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                topics TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ref_code TEXT UNIQUE NOT NULL,
                given_name TEXT NOT NULL,
                contact TEXT NOT NULL,
                topic TEXT NOT NULL,
                description TEXT,
                preferred_date TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS sessions_schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id INTEGER NOT NULL,
                session_date TEXT NOT NULL,
                slot_time TEXT NOT NULL,
                lawyer_id INTEGER NOT NULL,
                FOREIGN KEY (appointment_id) REFERENCES appointments(id),
                FOREIGN KEY (lawyer_id) REFERENCES lawyers(id)
            );
            CREATE UNIQUE INDEX IF NOT EXISTS idx_sessions_schedule_slot
                ON sessions_schedule (session_date, slot_time, lawyer_id);
        ''')


def _generate_ref():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


def _ref_exists(ref_code):
    with get_conn() as conn:
        row = conn.execute(
            'SELECT 1 FROM appointments WHERE ref_code = ?', (ref_code,)
        ).fetchone()
        return row is not None


def create_appointment(given_name, contact, topic, description, preferred_date):
    ref_code = _generate_ref()
    while _ref_exists(ref_code):
        ref_code = _generate_ref()
    with get_conn() as conn:
        conn.execute(
            'INSERT INTO appointments (ref_code, given_name, contact, topic, description, preferred_date)'
            ' VALUES (?, ?, ?, ?, ?, ?)',
            (ref_code, given_name, contact, topic, description, preferred_date)
        )
    return ref_code


def get_user_by_username(username):
    with get_conn() as conn:
        row = conn.execute(
            'SELECT id, username, password_hash FROM users WHERE username = ?',
            (username,)
        ).fetchone()
        return dict(row) if row else None


def get_appointment_public(ref_code):
    with get_conn() as conn:
        row = conn.execute(
            'SELECT ref_code, topic, preferred_date FROM appointments WHERE ref_code = ?',
            (ref_code,)
        ).fetchone()
        return dict(row) if row else None


def next_clinic_dates(n=4):
    dates = []
    d = date.today() + timedelta(days=1)
    while len(dates) < n:
        if d.weekday() in (1, 3):
            dates.append(d)
        d += timedelta(days=1)
    return dates


def get_next_clinic_dates(n=4):
    dates = []
    d = date.today() + timedelta(days=1)
    while len(dates) < n:
        if d.weekday() in (1, 3):
            dates.append(d.strftime('%Y-%m-%d'))
        d += timedelta(days=1)
    return dates


def format_date(d):
    if d is None:
        return 'No date preference given'
    if isinstance(d, str):
        d = datetime.strptime(d, '%Y-%m-%d').date()
    return f"{DAY_NAMES[d.weekday()]} {d.day} {MONTH_NAMES[d.month - 1]}"


def format_session_date(date_str):
    if not date_str:
        return 'No preference'
    d = datetime.strptime(date_str, '%Y-%m-%d').date()
    return f"{DAY_NAMES[d.weekday()]} {d.day} {MONTH_NAMES[d.month - 1]}"


def get_sessions_for_date(date_str):
    with get_conn() as conn:
        rows = conn.execute('''
            SELECT ss.slot_time, ss.lawyer_id,
                   a.given_name, a.topic, a.ref_code, a.id as appointment_id
            FROM sessions_schedule ss
            JOIN appointments a ON ss.appointment_id = a.id
            WHERE ss.session_date = ?
        ''', (date_str,)).fetchall()
        result = {}
        for r in rows:
            result[r['slot_time'] + '_' + str(r['lawyer_id'])] = dict(r)
        return result


def assign_request(ref_code, lawyer_id, slot_time, session_date):
    with get_conn() as conn:
        appt = conn.execute(
            'SELECT id, given_name, topic FROM appointments WHERE ref_code = ? AND status = ?',
            (ref_code, 'pending')
        ).fetchone()
        if not appt:
            return {'ok': False, 'reason': 'conflict'}

        lawyer = conn.execute(
            'SELECT name, topics FROM lawyers WHERE id = ?',
            (lawyer_id,)
        ).fetchone()
        if not lawyer:
            return {'ok': False, 'reason': 'conflict'}

        lawyer_topics = [t.strip() for t in lawyer['topics'].split(',')]
        if appt['topic'] not in lawyer_topics:
            return {'ok': False, 'reason': 'topic'}

        try:
            conn.execute(
                'INSERT INTO sessions_schedule (appointment_id, session_date, slot_time, lawyer_id)'
                ' VALUES (?, ?, ?, ?)',
                (appt['id'], session_date, slot_time, lawyer_id)
            )
            conn.execute(
                'UPDATE appointments SET status = ? WHERE id = ?',
                ('assigned', appt['id'])
            )
        except sqlite3.IntegrityError:
            return {'ok': False, 'reason': 'taken'}

        return {
            'ok': True,
            'cell': {
                'given_name': appt['given_name'],
                'topic': appt['topic'],
                'appointment_id': appt['id'],
            }
        }


def unassign_request(appointment_id):
    with get_conn() as conn:
        row = conn.execute(
            'SELECT a.ref_code, a.given_name, a.topic, a.preferred_date'
            ' FROM sessions_schedule ss'
            ' JOIN appointments a ON ss.appointment_id = a.id'
            ' WHERE ss.appointment_id = ?',
            (appointment_id,)
        ).fetchone()
        if not row:
            return {'ok': False, 'reason': 'not_found'}

        conn.execute('DELETE FROM sessions_schedule WHERE appointment_id = ?', (appointment_id,))
        conn.execute(
            'UPDATE appointments SET status = ? WHERE id = ?',
            ('pending', appointment_id)
        )

        return {
            'ok': True,
            'pending': {
                'ref_code': row['ref_code'],
                'given_name': row['given_name'],
                'topic': row['topic'],
                'preferred_date_label': format_session_date(row['preferred_date']),
            }
        }


def get_pending_requests():
    with get_conn() as conn:
        rows = conn.execute('''
            SELECT ref_code, given_name, topic, preferred_date
            FROM appointments
            WHERE status = 'pending'
            ORDER BY created_at ASC
        ''').fetchall()
        return [dict(r) for r in rows]


def get_lawyers():
    with get_conn() as conn:
        rows = conn.execute(
            'SELECT id, name, topics FROM lawyers ORDER BY id'
        ).fetchall()
        return [dict(r) for r in rows]
