import sqlite3
import os
import secrets
import string
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clinic.db')

TOPICS = ['Tenancy', 'Employment', 'Family', 'Debt']

TOPIC_LABELS = {
    'Tenancy': 'Tenancy — renting a home or being evicted',
    'Employment': 'Employment — work disputes or unfair treatment at work',
    'Family': 'Family — separation, custody or domestic issues',
    'Debt': 'Debt — unpaid bills, bailiffs or creditor pressure',
}

SLOT_TIMES = ['18:30', '19:00', '19:30', '20:00', '20:30']

SEED_LAWYERS = [
    ('Dr. Amara Osei', ['Tenancy', 'Debt']),
    ('Ms. Priya Nair', ['Employment', 'Family']),
    ('Mr. Tom Beckett', ['Tenancy', 'Employment']),
    ('Dr. Lin Zhao', ['Family', 'Debt']),
]

SEED_APPOINTMENTS = [
    ('James', '07700 900001', 'Tenancy', 'Landlord not returning deposit',
     '2026-11-04', '18:30', 'Dr. Amara Osei', 'yes',
     'Send template letter by 2026-11-18', '2026-11-18', 0),
    ('Yuki', '07700 900002', 'Employment', 'Unfair dismissal claim',
     '2026-11-04', '19:00', 'Ms. Priya Nair', 'yes',
     None, None, None),
    ('Carlos', '07700 900003', 'Family', 'Custody arrangement query',
     '2026-11-06', '18:30', 'Ms. Priya Nair', 'no',
     None, None, None),
    ('Fatima', '07700 900004', 'Debt', 'Bailiff letters arrived',
     '2026-11-06', '19:00', 'Dr. Amara Osei', 'yes',
     'Check council tax situation by 2026-11-25', '2026-11-25', 0),
    ('Ravi', '07700 900005', 'Employment', 'Zero-hours contract issue',
     '2026-11-11', '18:30', 'Mr. Tom Beckett', 'yes',
     None, None, None),
    ('Sophie', '07700 900006', 'Tenancy', 'Notice to quit — rights unclear',
     '2026-11-13', '20:00', 'Dr. Amara Osei', 'yes',
     'Follow up on notice period legality by 2026-11-27', '2026-11-27', 1),
]


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    conn = _connect()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS lawyers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS lawyer_topics (
            lawyer_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            PRIMARY KEY (lawyer_id, topic),
            FOREIGN KEY (lawyer_id) REFERENCES lawyers(id)
        );
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            contact TEXT NOT NULL,
            topic TEXT NOT NULL,
            description TEXT NOT NULL,
            slot_date TEXT NOT NULL,
            slot_time TEXT NOT NULL,
            lawyer_id INTEGER,
            reference_code TEXT UNIQUE,
            attended TEXT,
            follow_up_note TEXT,
            follow_up_date TEXT,
            follow_up_resolved INTEGER,
            FOREIGN KEY (lawyer_id) REFERENCES lawyers(id)
        );
    ''')
    conn.commit()

    if conn.execute('SELECT COUNT(*) FROM lawyers').fetchone()[0] == 0:
        _seed(conn)

    conn.close()


def _seed(conn):
    for name, _ in SEED_LAWYERS:
        conn.execute('INSERT INTO lawyers (name) VALUES (?)', (name,))
    conn.commit()

    for name, topics in SEED_LAWYERS:
        lawyer_id = conn.execute(
            'SELECT id FROM lawyers WHERE name = ?', (name,)
        ).fetchone()['id']
        for topic in topics:
            conn.execute(
                'INSERT INTO lawyer_topics (lawyer_id, topic) VALUES (?, ?)',
                (lawyer_id, topic)
            )
    conn.commit()

    for row in SEED_APPOINTMENTS:
        (first_name, contact, topic, description,
         slot_date, slot_time, lawyer_name, attended,
         follow_up_note, follow_up_date, follow_up_resolved) = row
        lawyer_id = conn.execute(
            'SELECT id FROM lawyers WHERE name = ?', (lawyer_name,)
        ).fetchone()['id']
        ref = _fresh_ref(conn)
        conn.execute(
            'INSERT INTO appointments '
            '(first_name, contact, topic, description, slot_date, slot_time, '
            'lawyer_id, reference_code, attended, follow_up_note, follow_up_date, follow_up_resolved) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
            (first_name, contact, topic, description, slot_date, slot_time,
             lawyer_id, ref, attended, follow_up_note, follow_up_date, follow_up_resolved)
        )
    conn.commit()


def _fresh_ref(conn):
    chars = string.ascii_uppercase + string.digits
    while True:
        ref = ''.join(secrets.choice(chars) for _ in range(6))
        if not conn.execute(
            'SELECT id FROM appointments WHERE reference_code = ?', (ref,)
        ).fetchone():
            return ref


def _upcoming_dates():
    today = date.today()
    dates = []
    d = today
    while len(dates) < 4:
        if d.weekday() in (1, 3):
            dates.append(d)
        d += timedelta(days=1)
    return dates


def _fmt_date(d):
    return f"{d.strftime('%A')} {d.day} {d.strftime('%B %Y')}"


def _fmt_time(t):
    h, m = map(int, t.split(':'))
    suffix = 'pm' if h >= 12 else 'am'
    h12 = h - 12 if h > 12 else (12 if h == 0 else h)
    return f"{h12}:{m:02d} {suffix}"


def get_slots_data(topic):
    conn = _connect()
    lawyer_ids = [
        row['lawyer_id'] for row in conn.execute(
            'SELECT lawyer_id FROM lawyer_topics WHERE topic = ?', (topic,)
        ).fetchall()
    ]

    result = {'dates': [], 'all_full': True}

    for d in _upcoming_dates():
        date_str = str(d)
        slots = []
        for t in SLOT_TIMES:
            if lawyer_ids:
                placeholders = ','.join('?' * len(lawyer_ids))
                booked_ids = {
                    row['lawyer_id'] for row in conn.execute(
                        f'SELECT lawyer_id FROM appointments '
                        f'WHERE slot_date = ? AND slot_time = ? AND lawyer_id IN ({placeholders})',
                        [date_str, t] + lawyer_ids
                    ).fetchall()
                }
            else:
                booked_ids = set()

            available = any(lid not in booked_ids for lid in lawyer_ids)
            if available:
                result['all_full'] = False

            slots.append({
                'value': f'{date_str}_{t}',
                'label': _fmt_time(t),
                'available': available,
            })

        result['dates'].append({
            'date': date_str,
            'label': _fmt_date(d),
            'slots': slots,
        })

    conn.close()
    return result


def book_appointment(first_name, contact, topic, description, slot_date, slot_time):
    conn = sqlite3.connect(DB_PATH, isolation_level=None, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    try:
        conn.execute('BEGIN EXCLUSIVE')

        lawyer_ids = [
            row['lawyer_id'] for row in conn.execute(
                'SELECT lawyer_id FROM lawyer_topics WHERE topic = ?', (topic,)
            ).fetchall()
        ]

        if not lawyer_ids:
            conn.execute('ROLLBACK')
            return None, 'taken'

        placeholders = ','.join('?' * len(lawyer_ids))
        booked_ids = {
            row['lawyer_id'] for row in conn.execute(
                f'SELECT lawyer_id FROM appointments '
                f'WHERE slot_date = ? AND slot_time = ? AND lawyer_id IN ({placeholders})',
                [slot_date, slot_time] + lawyer_ids
            ).fetchall()
        }

        free = [lid for lid in lawyer_ids if lid not in booked_ids]
        if not free:
            conn.execute('ROLLBACK')
            return None, 'taken'

        chars = string.ascii_uppercase + string.digits
        ref = ''.join(secrets.choice(chars) for _ in range(6))
        while conn.execute(
            'SELECT id FROM appointments WHERE reference_code = ?', (ref,)
        ).fetchone():
            ref = ''.join(secrets.choice(chars) for _ in range(6))

        conn.execute(
            'INSERT INTO appointments '
            '(first_name, contact, topic, description, slot_date, slot_time, lawyer_id, reference_code) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (first_name, contact, topic, description, slot_date, slot_time, free[0], ref)
        )
        conn.execute('COMMIT')
        return ref, None

    except Exception:
        try:
            conn.execute('ROLLBACK')
        except Exception:
            pass
        raise
    finally:
        conn.close()


def get_booking_by_ref(ref):
    conn = _connect()
    row = conn.execute(
        'SELECT first_name, slot_date, slot_time, reference_code '
        'FROM appointments WHERE reference_code = ?',
        (ref,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    d = date.fromisoformat(row['slot_date'])
    return {
        'first_name': row['first_name'],
        'slot_date_label': _fmt_date(d),
        'slot_time_label': _fmt_time(row['slot_time']),
        'reference_code': row['reference_code'],
    }
