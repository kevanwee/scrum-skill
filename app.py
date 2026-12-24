import argparse
import os
import socket
import sys

from flask import Flask, jsonify, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.secret_key = os.urandom(24)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/book', methods=['GET', 'POST'])
def book():
    if request.method == 'GET':
        topic = request.args.get('topic', '')
        slots_data = db.get_slots_data(topic) if topic in db.TOPICS else None
        return render_template('book.html',
                               topic=topic,
                               slots_data=slots_data,
                               topic_labels=db.TOPIC_LABELS,
                               topics=db.TOPICS,
                               form_data={},
                               errors={})

    if request.form.get('show_slots'):
        topic = request.form.get('topic', '')
        return redirect(url_for('book', topic=topic))

    first_name = request.form.get('first_name', '').strip()
    contact = request.form.get('contact', '').strip()
    topic = request.form.get('topic', '').strip()
    description = request.form.get('description', '').strip()
    slot = request.form.get('slot', '').strip()

    errors = {}
    if not first_name:
        errors['first_name'] = 'Please fill in this field'
    if not contact:
        errors['contact'] = 'Please fill in this field'
    if not topic or topic not in db.TOPICS:
        errors['topic'] = 'Please fill in this field'
    if not description:
        errors['description'] = 'Please fill in this field'
    elif len(description) > 200:
        errors['description'] = 'Description must be 200 characters or fewer'
    if not slot:
        errors['slot'] = 'Please fill in this field'

    if errors:
        slots_data = db.get_slots_data(topic) if topic in db.TOPICS else None
        return render_template('book.html',
                               topic=topic,
                               slots_data=slots_data,
                               topic_labels=db.TOPIC_LABELS,
                               topics=db.TOPICS,
                               form_data={
                                   'first_name': first_name,
                                   'contact': contact,
                                   'topic': topic,
                                   'description': description,
                                   'slot': slot,
                               },
                               errors=errors)

    slot_parts = slot.split('_', 1)
    if len(slot_parts) != 2:
        errors['slot'] = 'Please fill in this field'
        slots_data = db.get_slots_data(topic) if topic in db.TOPICS else None
        return render_template('book.html',
                               topic=topic,
                               slots_data=slots_data,
                               topic_labels=db.TOPIC_LABELS,
                               topics=db.TOPICS,
                               form_data={
                                   'first_name': first_name,
                                   'contact': contact,
                                   'topic': topic,
                                   'description': description,
                                   'slot': '',
                               },
                               errors=errors)

    slot_date, slot_time = slot_parts

    ref, error = db.book_appointment(
        first_name, contact, topic, description, slot_date, slot_time
    )

    if error == 'taken':
        slots_data = db.get_slots_data(topic)
        return render_template('book.html',
                               topic=topic,
                               slots_data=slots_data,
                               topic_labels=db.TOPIC_LABELS,
                               topics=db.TOPICS,
                               form_data={
                                   'first_name': first_name,
                                   'contact': contact,
                                   'topic': topic,
                                   'description': description,
                                   'slot': '',
                               },
                               errors={'slot': 'That slot was just taken — please choose another'})

    return redirect(url_for('confirm', ref=ref))


@app.route('/slots')
def slots():
    topic = request.args.get('topic', '')
    if topic not in db.TOPICS:
        return jsonify({'error': 'unknown topic'}), 400
    return jsonify(db.get_slots_data(topic))


@app.route('/confirm/<ref>')
def confirm(ref):
    booking = db.get_booking_by_ref(ref)
    if not booking:
        return redirect(url_for('index'))
    return render_template('confirm.html', booking=booking)


def _get_lan_ip():
    try:
        return socket.gethostbyname(socket.gethostname())
    except Exception:
        return 'your-laptop-ip'


def _port_in_use(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(('0.0.0.0', port))
        s.close()
        return False
    except OSError:
        return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=5000)
    args = parser.parse_args()
    port = args.port

    if _port_in_use(port):
        print(f'Port {port} is already in use — try: python app.py --port {port + 1}')
        sys.exit(1)

    lan_ip = _get_lan_ip()
    print(
        f'Harbour Street Legal Clinic is running at http://localhost:{port}'
        f' — on the local network use http://{lan_ip}:{port}'
    )

    db.init_db()
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
