from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import bcrypt
import db

auth_bp = Blueprint('auth', __name__)


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please sign in to continue.')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    username = ''
    error = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = db.get_user_by_username(username)
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            session.clear()
            session.permanent = True
            session['user_id'] = user['id']
            return redirect(url_for('dashboard'))

        error = 'Username or password is incorrect'

    return render_template('login.html', username=username, error=error)


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))
