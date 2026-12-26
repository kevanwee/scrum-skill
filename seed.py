import db
import bcrypt


def run():
    db.init_db()
    with db.get_conn() as conn:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            password_hash = bcrypt.hashpw(b'clinic2024', bcrypt.gensalt()).decode('utf-8')
            conn.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                ('coordinator', password_hash)
            )

        if conn.execute("SELECT COUNT(*) FROM appointments").fetchone()[0] > 0:
            print("Seed skipped: data already present.")
            return

        conn.execute("INSERT INTO lawyers (name, topics) VALUES ('Maya Patel', 'tenancy,employment')")
        conn.execute("INSERT INTO lawyers (name, topics) VALUES ('Sam Okafor', 'family,debt')")
        conn.execute("INSERT INTO lawyers (name, topics) VALUES ('Lena Brandt', 'tenancy,family')")

        maya_id = conn.execute("SELECT id FROM lawyers WHERE name = 'Maya Patel'").fetchone()[0]
        sam_id = conn.execute("SELECT id FROM lawyers WHERE name = 'Sam Okafor'").fetchone()[0]

        clinic_dates = db.next_clinic_dates(6)
        d = [cd.strftime('%Y-%m-%d') for cd in clinic_dates]

        pending_rows = [
            ('TK7M2P', 'Ana Costa',     '555-0101',               'tenancy',    'Having trouble with my landlord not returning my deposit.', d[1], 'pending'),
            ('QR5NX8', 'James Obi',     'james.obi@email.example', 'debt',       'Debt collector contacting me for an amount I do not recognise.', d[2], 'pending'),
            ('BV3WY9', 'Priya Nair',    '555-0303',               'family',     'Child arrangements after separation.', None,  'pending'),
            ('CL6DZ1', 'Marcus Webb',   'marcus.webb@email.example','employment','I was dismissed without notice or explanation.', d[3], 'pending'),
            ('FH4EA2', 'Sofia Djordic', '555-0505',               'tenancy',    'Landlord refusing repairs to heating system.', d[4] if len(d) > 4 else None, 'pending'),
        ]
        for row in pending_rows:
            conn.execute(
                'INSERT INTO appointments (ref_code, given_name, contact, topic, description, preferred_date, status)'
                ' VALUES (?, ?, ?, ?, ?, ?, ?)',
                row
            )

        assigned_rows = [
            ('JM9PQR', 'Reza Tehrani',    '555-0606',               'employment', 'Workplace discrimination claim.', d[0], 'assigned'),
            ('ST2UVW', 'Fatima Al-Hassan','fatima.h@email.example',  'family',     'Divorce and financial settlement.', d[0], 'assigned'),
        ]
        for row in assigned_rows:
            conn.execute(
                'INSERT INTO appointments (ref_code, given_name, contact, topic, description, preferred_date, status)'
                ' VALUES (?, ?, ?, ?, ?, ?, ?)',
                row
            )

        reza_id = conn.execute("SELECT id FROM appointments WHERE ref_code = 'JM9PQR'").fetchone()[0]
        fatima_id = conn.execute("SELECT id FROM appointments WHERE ref_code = 'ST2UVW'").fetchone()[0]

        conn.execute(
            'INSERT INTO sessions_schedule (appointment_id, session_date, slot_time, lawyer_id) VALUES (?, ?, ?, ?)',
            (reza_id, d[0], '18:30', maya_id)
        )
        conn.execute(
            'INSERT INTO sessions_schedule (appointment_id, session_date, slot_time, lawyer_id) VALUES (?, ?, ?, ?)',
            (fatima_id, d[0], '19:00', sam_id)
        )

    print("Seed complete.")


if __name__ == '__main__':
    run()
