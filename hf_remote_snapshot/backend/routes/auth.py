"""Authentication routes."""

import os

from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
import logging

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)
IS_HF_SPACES = os.environ.get('SPACE_ID') is not None


def _is_demo_mode():
    """Treat Hugging Face Spaces as a demo deployment that should not require login."""
    return IS_HF_SPACES


@auth_bp.route('/')
def index():
    """Redirect to dashboard if logged in, otherwise to login"""
    if _is_demo_mode():
        return redirect(url_for('auth.dashboard'))
    if 'admin_logged_in' in session and session.get('admin_logged_in'):
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication"""
    if _is_demo_mode():
        session.permanent = True
        session['admin_logged_in'] = True
        session['admin_username'] = 'hf-demo'
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        # Hardcoded admin credentials
        if username == 'admin' and password == 'admin123':
            session.permanent = True
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return redirect(url_for('auth.dashboard'))
        else:
            return render_template('login.html', error='Sai tai khoan hoac mat khau')
    
    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    if _is_demo_mode():
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/dashboard')
def dashboard():
    """Dashboard page (requires login)"""
    if _is_demo_mode():
        session.permanent = True
        session['admin_logged_in'] = True
        session['admin_username'] = 'hf-demo'
        return render_template('home.html')
    if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
        return redirect(url_for('auth.login'))
    return render_template('home.html')


# Helper decorators
def login_required(f):
    """Decorator to require login for protected HTML routes"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if _is_demo_mode():
            return f(*args, **kwargs)
        if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def api_login_required(f):
    """Decorator to require login for protected API endpoints"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if _is_demo_mode():
            return f(*args, **kwargs)
        if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
            return jsonify({'error': 'Unauthorized - Please login first'}), 401
        return f(*args, **kwargs)
    return decorated_function
