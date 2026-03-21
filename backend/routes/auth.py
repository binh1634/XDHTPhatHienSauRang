"""
Authentication routes
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
import logging

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def index():
    """Redirect to dashboard if logged in, otherwise to login"""
    if 'admin_logged_in' in session and session.get('admin_logged_in'):
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication"""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        # Hardcoded admin credentials
        if username == 'admin' and password == 'admin123':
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
    return redirect(url_for('auth.login'))


@auth_bp.route('/dashboard')
def dashboard():
    """Dashboard page (requires login)"""
    if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
        return redirect(url_for('auth.login'))
    return render_template('home.html')


# Helper decorators
def login_required(f):
    """Decorator to require login for protected HTML routes"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def api_login_required(f):
    """Decorator to require login for protected API endpoints"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
            return jsonify({'error': 'Unauthorized - Please login first'}), 401
        return f(*args, **kwargs)
    return decorated_function
