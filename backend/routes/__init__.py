"""Backend routes module"""

from .auth import auth_bp, login_required, api_login_required
from .history import history_bp
from .predict import predict_bp
from .report import report_bp

__all__ = ['auth_bp', 'history_bp', 'predict_bp', 'report_bp', 'login_required', 'api_login_required']
