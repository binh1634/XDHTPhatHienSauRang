"""
Configuration file for Dental Cavity Detection Backend
"""

import os
from pathlib import Path

# Project root paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
BACKEND_ROOT = PROJECT_ROOT / "backend"
FRONTEND_ROOT = PROJECT_ROOT / "frontend"
MODELS_ROOT = BACKEND_ROOT / "models"  # Backend-local weight storage
DATA_ROOT = PROJECT_ROOT / "data"

# Backend paths
UPLOAD_FOLDER = BACKEND_ROOT / "uploads"
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# Template and Static paths
TEMPLATE_FOLDER = FRONTEND_ROOT / "templates"
STATIC_FOLDER = FRONTEND_ROOT / "static"

# Model paths
YOLO_WEIGHTS = MODELS_ROOT / "yolo_weights.pt"
UNET_WEIGHTS = MODELS_ROOT / "unet_dental.pth"

# Flask config
FLASK_SECRET_KEY = "dental_care_pro_secret_key_2026"
FLASK_DEBUG = False
FLASK_HOST = "127.0.0.1"
FLASK_PORT = 5000

# Device for models (cuda or cpu)
try:
    import torch
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
except:
    DEVICE = "cpu"

# PDF config
PDF_FONT_PATH = BACKEND_ROOT / "fonts"
PDF_FONT_NAME = "DejaVu"

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

def ensure_directories():
    """Ensure all required directories exist"""
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    TEMPLATE_FOLDER.mkdir(parents=True, exist_ok=True)
    STATIC_FOLDER.mkdir(parents=True, exist_ok=True)
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    MODELS_ROOT.mkdir(parents=True, exist_ok=True)
    PDF_FONT_PATH.mkdir(parents=True, exist_ok=True)
