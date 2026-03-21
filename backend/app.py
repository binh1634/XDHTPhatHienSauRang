"""
Main Flask Application for Dental Cavity Detection
Restructured backend with routes and services
"""

import sys
import os
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from flask import Flask, jsonify
from datetime import timedelta
import logging

from backend.utils import (
    FLASK_SECRET_KEY, FLASK_HOST, FLASK_PORT,
    TEMPLATE_FOLDER, STATIC_FOLDER,
    MAX_FILE_SIZE, LOG_LEVEL, LOG_FORMAT,
    ensure_directories
)
from backend.routes import auth_bp, history_bp, predict_bp, report_bp
from backend.services import inference_service

# Configure logging
logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(
    __name__,
    template_folder=str(TEMPLATE_FOLDER),
    static_folder=str(STATIC_FOLDER),
    static_url_path='/static'
)

# Configure
app.config['SECRET_KEY'] = FLASK_SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
app.config['SESSION_COOKIE_SECURE'] = True  # Ensure cookies are secure
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'None'  # Allow cross-origin requests
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=1)

# Update session configuration for Hugging Face Spaces
app.config['SESSION_COOKIE_SECURE'] = True  # Ensure cookies are secure
app.config['SESSION_COOKIE_SAMESITE'] = 'None'  # Allow cross-origin requests

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(history_bp)
app.register_blueprint(predict_bp)
app.register_blueprint(report_bp)

# Make sessions permanent
@app.before_request
def make_session_permanent():
    """Make session permanent for all requests"""
    from flask import session
    session.permanent = True

# Error handlers
@app.errorhandler(401)
def unauthorized(error):
    """Handle 401 errors"""
    return jsonify({'error': 'Unauthorized'}), 401

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    from backend.utils import MAX_FILE_SIZE
    return jsonify({
        'error': f'File too large. Max size: {MAX_FILE_SIZE / (1024*1024):.0f}MB'
    }), 413

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


# Initialize models on startup (optional, can be lazy-loaded)
def initialize_app():
    """Initialize application"""
    ensure_directories()
    logger.info("=" * 60)
    logger.info("Dental Cavity Detection - Restructured Backend")
    logger.info("=" * 60)
    
    try:
        inference_service.initialize()
        if inference_service.model_initialized:
            logger.info("✓ Models initialized successfully")
        else:
            logger.warning("⚠ Models will be lazy-loaded on first request")
    except Exception as e:
        logger.warning(f"Models will be lazy-loaded: {e}")
    
    logger.info(f"Template folder: {TEMPLATE_FOLDER}")
    logger.info(f"Static folder: {STATIC_FOLDER}")
    logger.info("=" * 60)


if __name__ == '__main__':
    initialize_app()
    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=False,
        use_reloader=False
    )
