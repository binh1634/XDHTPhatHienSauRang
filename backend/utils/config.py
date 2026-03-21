"""
Configuration file for Dental Cavity Detection Backend
"""

import os
from pathlib import Path

# Project root paths - Adjusted for Hugging Face Spaces
PROJECT_ROOT = Path(__file__).parent.parent.parent
BACKEND_ROOT = PROJECT_ROOT / "backend"
FRONTEND_ROOT = PROJECT_ROOT / "frontend"

# Check if running on Hugging Face Spaces
IS_HF_SPACES = os.environ.get('SPACE_ID') is not None

if IS_HF_SPACES:
    # On Hugging Face Spaces, models are in root/models
    MODELS_ROOT = PROJECT_ROOT / "models"
    DATA_ROOT = PROJECT_ROOT / "data"
    UPLOAD_FOLDER = PROJECT_ROOT / "backend" / "uploads"
    PDF_FONT_PATH = PROJECT_ROOT / "backend" / "fonts"
else:
    # Local development paths
    MODELS_ROOT = BACKEND_ROOT / "models"
    DATA_ROOT = PROJECT_ROOT / "data"
    UPLOAD_FOLDER = BACKEND_ROOT / "uploads"
    PDF_FONT_PATH = BACKEND_ROOT / "fonts"

REPORTS_FOLDER = PROJECT_ROOT / "backend" / "reports"
STORAGE_FOLDER = PROJECT_ROOT / "backend" / "storage"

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
FLASK_HOST = "0.0.0.0" if IS_HF_SPACES else "127.0.0.1"
FLASK_PORT = int(os.environ.get('PORT', 7860)) if IS_HF_SPACES else 5000

# Device for models (cuda or cpu)
try:
    import torch
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
except:
    DEVICE = "cpu"

# PDF config
PDF_FONT_NAME = "DejaVu"

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

def ensure_directories():
    """Ensure all required directories exist"""
    try:
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        REPORTS_FOLDER.mkdir(parents=True, exist_ok=True)
        STORAGE_FOLDER.mkdir(parents=True, exist_ok=True)
        if not IS_HF_SPACES:
            TEMPLATE_FOLDER.mkdir(parents=True, exist_ok=True)
            STATIC_FOLDER.mkdir(parents=True, exist_ok=True)
            MODELS_ROOT.mkdir(parents=True, exist_ok=True)
            PDF_FONT_PATH.mkdir(parents=True, exist_ok=True)
        print(f"✓ Directories ensured. Upload folder: {UPLOAD_FOLDER}")
        print(f"✓ Models - YOLO: {YOLO_WEIGHTS.exists()}, UNet: {UNET_WEIGHTS.exists()}")
    except Exception as e:
        print(f"⚠ Directory creation warning: {e}")
