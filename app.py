from datetime import timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import db
import seed
from auth import auth_bp, login_required

app = Flask(__name__)
app.secret_key = 'harbour-street-clinic-local-dev-only'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=8)

app.register_blueprint(auth_bp)
app.jinja_env.filters['format_date'] = db.format_date
app.jinja_env.filters['format_session_date'] = db.format_session_date

TIME_SLOTS = ['18:30', '19:00', '19:30', '20:00', '20:30']


@app.before_request
def enforce_access():
    protected = (
        request.path.startswith('/admin/')
        or request.path == '/dashboard'
        or request.path.startswith('/dashboard/')
    )
    if protected:
        if 'user_id' not in session:
            flash('Please sign in to continue.')
            return redirect(url_for('auth.login'))
        session.modified = True

TOPICS = [
    ('tenancy', 'Tenancy'),
    ('employment', 'Employment'),
    ('family', 'Family'),
    ('debt', 'Debt'),
]


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/request', methods=['GET', 'POST'])
def appointment_request():
    clinic_dates = db.next_clinic_dates()
    errors = {}
    form_data = {}

    if request.method == 'POST':
        given_name = request.form.get('given_name', '').strip()
        contact = request.form.get('contact', '').strip()
        topic = request.form.get('topic', '').strip()
        description = request.form.get('description', '').strip()
        preferred_date = request.form.get('preferred_date', '').strip()

        form_data = {
            'given_name': given_name,
            'contact': contact,
            'topic': topic,
            'description': description,
            'preferred_date': preferred_date,
        }

        if not given_name:
            errors['given_name'] = 'Please enter your name.'
        if not contact:
            errors['contact'] = 'Please enter a phone number or email address.'
        if not topic:
            errors['topic'] = 'Please choose a topic.'

        if not errors:
            stored_date = preferred_date if preferred_date else None
            ref_code = db.create_appointment(
                given_name, contact, topic, description, stored_date
            )
            return redirect(url_for('confirmation', ref=ref_code))

    return render_template(
        'request.html',
        topics=TOPICS,
        clinic_dates=clinic_dates,
        errors=errors,
        form_data=form_data,
    )


@app.route('/confirmation/<ref>')
def confirmation(ref):
    appt = db.get_appointment_public(ref)
    if not appt:
        return redirect(url_for('index'))
    return render_template('confirmation.html', appt=appt)


@app.route('/dashboard')
@login_required
def dashboard():
    next_dates = db.get_next_clinic_dates()
    selected_date = request.args.get('date', next_dates[0] if next_dates else None)
    next_dates_labeled = [(d, db.format_session_date(d)) for d in next_dates]
    sessions = db.get_sessions_for_date(selected_date) if selected_date else {}
    lawyers = db.get_lawyers()
    pending = db.get_pending_requests()
    return render_template(
        'dashboard.html',
        selected_date=selected_date,
        next_dates_labeled=next_dates_labeled,
        sessions=sessions,
        lawyers=lawyers,
        pending=pending,
        time_slots=TIME_SLOTS,
    )


@app.route('/assign', methods=['POST'])
@login_required
def assign():
    data = request.get_json()
    result = db.assign_request(
        data['ref_code'],
        data['lawyer_id'],
        data['slot_time'],
        data['session_date'],
    )
    return jsonify(result)


@app.route('/unassign', methods=['POST'])
@login_required
def unassign():
    data = request.get_json()
    result = db.unassign_request(data['appointment_id'])
    return jsonify(result)


if __name__ == '__main__':
    db.init_db()
    seed.run()
    app.run(host='0.0.0.0', port=5000, debug=False)
