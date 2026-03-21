"""
Run Flask application for Dental Cavity Detection
Restructured version with backend/frontend separation
"""

import sys
import os
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app import app
from backend.utils import FLASK_HOST, FLASK_PORT
from backend.services import inference_service


def _get_arg(name, default=None):
    """Parse command line arguments"""
    if f"--{name}" in sys.argv:
        try:
            i = sys.argv.index(f"--{name}")
            return sys.argv[i+1]
        except Exception:
            return default
    return os.environ.get(f"FLASK_RUN_{name.upper()}", default)


if __name__ == '__main__':
    print("=" * 70)
    print("Dental Cavity Detection - AI Dental Assistant (Restructured)")
    print("=" * 70)
    
    # Check models
    from backend.utils import YOLO_WEIGHTS, UNET_WEIGHTS
    
    yolo_exists = YOLO_WEIGHTS.exists()
    unet_exists = UNET_WEIGHTS.exists()
    
    print("\n📦 Model Status:")
    if yolo_exists:
        print(f"   ✓ YOLO weights: {YOLO_WEIGHTS}")
    else:
        print(f"   ✗ YOLO weights NOT FOUND: {YOLO_WEIGHTS}")
    
    if unet_exists:
        print(f"   ✓ UNet weights: {UNET_WEIGHTS}")
    else:
        print(f"   ✗ UNet weights NOT FOUND: {UNET_WEIGHTS}")
    
    print("\n📁 Folder Structure:")
    from backend.utils import TEMPLATE_FOLDER, STATIC_FOLDER, UPLOAD_FOLDER
    print(f"   ✓ Templates: {TEMPLATE_FOLDER}")
    print(f"   ✓ Static: {STATIC_FOLDER}")
    print(f"   ✓ Uploads: {UPLOAD_FOLDER}")
    
    print("\n" + "=" * 70)
    print("Starting Flask Application...")
    
    host = _get_arg('host', FLASK_HOST)
    port = int(_get_arg('port', FLASK_PORT))
    
    display_host = host if host != '0.0.0.0' else 'localhost'
    print(f"🌐 Open browser at: http://{display_host}:{port}")
    print(f"📝 Login: admin / admin123")
    print(f"⏹️  Press Ctrl+C to stop")
    print("=" * 70 + "\n")
    
    app.run(
        host=host,
        port=port,
        debug=False,
        use_reloader=False,
        threaded=True
    )
