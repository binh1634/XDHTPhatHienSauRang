"""
Flask backend for dental cavity detection web application
Simple version without heavy dependencies
"""

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory, make_response, session, redirect, url_for
from functools import wraps
import sys
import os
from werkzeug.utils import secure_filename
from pathlib import Path
import logging
from datetime import datetime
import json

# PDF generation
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import inch
from io import BytesIO

# Make sure backend modules are importable (for restructured project layout)
PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

from backend.services.pdf_service import PDFReportService
from backend.services.storage_service import storage_service
from backend.utils import REPORTS_FOLDER

# Font for Vietnamese support
try:
    font_path = PROJECT_ROOT / 'app' / 'DejaVuSans.ttf'
    pdfmetrics.registerFont(TTFont('DejaVu', str(font_path)))
    FONT_NAME = 'DejaVu'
    print("DejaVu font loaded successfully")
except Exception as e:
    FONT_NAME = 'Helvetica'
    print(f"Could not load DejaVu font, using Helvetica: {e}")

# TEMP: Force Helvetica for testing
FONT_NAME = 'DejaVu'
# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import inference class (support both legacy and restructured paths)
DentalCavityInference = None
try:
    # Preferred: new backend layout
    from backend.services.src.inference import DentalCavityInference
    logger.info("Imported DentalCavityInference from backend.services.src")
except Exception:
    try:
        # Fallback: legacy src folder (if still present)
        from src.inference import DentalCavityInference
        logger.info("Imported DentalCavityInference from src")
    except Exception as e:
        logger.error(f"Import failed: {e}")

# Flask app configuration
# The frontend templates & static files live in the `frontend/` folder.
ROOT_DIR = Path(__file__).parent.parent.resolve()
FRONTEND_DIR = ROOT_DIR / "frontend"

app = Flask(
    __name__, 
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static"),
    static_url_path='/static'
)

# Upload folder (used for storing uploaded images)
UPLOAD_FOLDER = ROOT_DIR / 'app' / 'uploads'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
app.secret_key = 'dental_care_pro_secret_key_2026'  # Secret key for sessions

# Create upload folder
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)

# Global variables
inference_system = None
model_initialized = False
model_weights = {'yolo': None, 'unet': None}
model_error = None

# MongoDB connection - DISABLED for now
# try:
#     from pymongo import MongoClient
#     # For local MongoDB
#     client = MongoClient('mongodb://localhost:27017/')
#     db = client['dental_cavity_db']
#     patients_collection = db['patients']
#     results_collection = db['results']
#     mongo_connected = True
#     logger.info("Connected to MongoDB")
# except Exception as e:
#     logger.warning(f"Could not connect to MongoDB: {e}. Running without database.")
#     mongo_connected = False
#     patients_collection = None
#     results_collection = None

# Temporarily disabled MongoDB
mongo_connected = False
patients_collection = None
results_collection = None

# Try to detect device
try:
    import torch
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
except:
    DEVICE = "cpu"


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def init_models(yolo_weights=None, unet_weights=None):
    """Initialize YOLO and UNet models"""
    global inference_system, model_initialized, model_weights
    
    if model_initialized:
        return True  # Already initialized
    
    try:
        logger.info("DEBUG: init_models called")
        
        logger.info("Initializing models...")
        logger.info(f"YOLO weights: {yolo_weights}")
        logger.info(f"UNet weights: {unet_weights}")
        logger.info(f"Device: {DEVICE}")
        
        inference_system = DentalCavityInference(
            yolo_weights=yolo_weights,
            unet_weights=unet_weights,
            device=DEVICE
        )
        logger.info(f"DEBUG: inference_system created, yolo: {inference_system.yolo_model is not None}, unet: {inference_system.unet_model is not None}")
        model_initialized = True
        model_weights['yolo'] = yolo_weights
        model_weights['unet'] = unet_weights
        logger.info("Models initialized successfully")
        return True
    except Exception as e:
        logger.info(f"DEBUG: init_models failed: {e}")
        import traceback
        logger.info(f"DEBUG: traceback: {traceback.format_exc()}")
        model_error = str(e)
        logger.error(f"Failed to initialize models: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        model_initialized = False
        return False


def ensure_models_initialized():
    """Lazy load models if not already initialized"""
    logger.info("DEBUG: ensure_models_initialized called")
    global model_initialized
    if not model_initialized:
        logger.info("DEBUG: Models not initialized, loading...")
        # Get project root directory
        project_root = Path(__file__).parent.parent
        yolo_weights = project_root / "models" / "yolo_weights.pt"
        unet_weights = project_root / "models" / "unet_dental.pth"
        
        logger.info(f"DEBUG: YOLO path: {yolo_weights}, exists: {yolo_weights.exists()}")
        logger.info(f"DEBUG: UNet path: {unet_weights}, exists: {unet_weights.exists()}")
        
        yolo_path = str(yolo_weights) if yolo_weights.exists() else None
        unet_path = str(unet_weights) if unet_weights.exists() else None
        
        logger.info(f"DEBUG: yolo_path: {yolo_path}")
        logger.info(f"DEBUG: unet_path: {unet_path}")
        
        if yolo_path:
            logger.info("DEBUG: Calling init_models")
            success = init_models(yolo_path, unet_path)
            logger.info(f"DEBUG: init_models returned: {success}")
        else:
            logger.info("DEBUG: YOLO weights not found")
    else:
        logger.info("DEBUG: Models already initialized")
    return model_initialized


# ============================================================
# AUTHENTICATION DECORATOR
# ============================================================

def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def api_login_required(f):
    """Decorator to require login for protected API endpoints"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session or not session.get('admin_logged_in'):
            return jsonify({'error': 'Unauthorized - Please login first'}), 401
        return f(*args, **kwargs)
    return decorated_function


# ============================================================
# ROUTES
# ============================================================

@app.route('/')
def index():
    """Redirect to dashboard if logged in, otherwise to login"""
    if 'admin_logged_in' in session and session.get('admin_logged_in'):
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication"""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        # Hardcoded admin credentials
        if username == 'admin' and password == 'admin123':
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Sai tài khoản hoặc mật khẩu')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard page (same as home.html but protected)"""
    return render_template('home.html', device=DEVICE, model_initialized=model_initialized)


# Provide blueprint-like endpoint names for templates that expect `auth.<name>`.
# This enables the frontend templates from the restructured project to work with the
# legacy app runner (app/run.py) without modifying the template files.
app.add_url_rule('/login', endpoint='auth.login', view_func=login, methods=['GET', 'POST'])
app.add_url_rule('/logout', endpoint='auth.logout', view_func=logout)
app.add_url_rule('/dashboard', endpoint='auth.dashboard', view_func=dashboard)


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'device': DEVICE,
        'model_initialized': model_initialized,
        'yolo_weights': model_weights['yolo'],
        'unet_weights': model_weights['unet'],
        'timestamp': datetime.now().isoformat()
    })


# @app.route('/api/save_patient', methods=['POST'])
# def save_patient():
#     """
#     Save patient information
#     """
#     print("save_patient route called")  # Debug
#     try:
#         data = request.get_json()
#         if not data:
#             return jsonify({'error': 'No data provided'}), 400
#         
#         patient_data = {
#             'name': data.get('name'),
#             'age': data.get('age'),
#             'gender': data.get('gender'),
#             'phone': data.get('phone'),
#             'address': data.get('address'),
#             'created_at': datetime.now().isoformat()
#         }
#         
#         if mongo_connected:
#             result = patients_collection.insert_one(patient_data)
#             patient_id = str(result.inserted_id)
#             patient_data['_id'] = patient_id
#             return jsonify({'success': True, 'patient_id': patient_id, 'patient': patient_data}), 201
#         else:
#             # If no MongoDB, just return success with local ID
#             patient_id = f"local_{datetime.now().timestamp()}"
#             patient_data['_id'] = patient_id
#             return jsonify({'success': True, 'patient_id': patient_id, 'patient': patient_data}), 201
#     
#     except Exception as e:
#         logger.error(f"Error saving patient: {e}")
#         return jsonify({'error': str(e)}), 500


@app.route('/api/predict', methods=['POST'])
@api_login_required
def predict():
    """
    Predict cavities in X-ray image
    """
    logger.info("DEBUG: predict() called")
    try:
        print("DEBUG: predict() called")
        
        # Try to initialize models if not already done
        ensure_models_initialized()
        
        print(f"DEBUG: model_initialized = {model_initialized}")
        
        if not model_initialized:
            return jsonify({'error': 'Models not found. Please ensure model files exist in models/ directory. DEBUG: init failed'}), 503
        
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'File type not allowed. Allowed: {ALLOWED_EXTENSIONS}'}), 400
        
        import cv2
        import numpy as np
        import base64
        from src.utils import normalize_image, denormalize_image
        
        # Save file
        filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        logger.info(f"Processing file: {filename}")
        
        # Read image in color mode (YOLO model requires 3 channels)
        image = cv2.imread(filepath, cv2.IMREAD_COLOR)
        if image is None:
            return jsonify({'error': 'Failed to read image'}), 400
        
        original = image.copy()
        
        # Convert to grayscale for processing if needed
        image_gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Normalize images
        image_normalized_gray = normalize_image(image_gray)  # For grayscale processing
        image_normalized_color = normalize_image(image)      # For UNet (expects 3 channels)

        # Mode selection (yolo | unet | both) - default both
        mode = request.form.get('mode', 'both') if request.form else request.args.get('mode', 'both')

        detections = []
        segmentations = []

    # YOLO-only mode
        if mode == 'yolo':
            detections = inference_system.detect_cavities_yolo(image)
            logger.info(f"YOLO mode: Found {len(detections)} cavities")

            # Draw boxes
            output_image = original.copy()
            for i, detection in enumerate(detections):
                x1, y1, x2, y2 = detection['bbox']
                conf = detection['confidence']
                cv2.rectangle(output_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                label = f"Cavity {i+1}"
                cv2.putText(output_image, label, (x1, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # UNet-only mode (segment whole image)
        elif mode == 'unet':
            h, w = image_normalized_color.shape[:2]
            # Use full-image bbox
            full_bbox = (0, 0, w, h)
            mask = inference_system.segment_cavity_unet(image_normalized_color, full_bbox)
            segmentations.append({
                'detection_idx': 0,
                'mask': mask.tolist() if isinstance(mask, np.ndarray) else mask
            })

            # Overlay mask on original
            output_image = original.copy()
            colored_mask = np.zeros_like(output_image)
            colored_mask[:, :, 1] = (mask * 255).astype('uint8')
            overlay = cv2.addWeighted(output_image, 0.7, colored_mask, 0.3, 0)
            output_image = overlay

    # Both (YOLO + UNet)
        else:
            detections = inference_system.detect_cavities_yolo(image)
            logger.info(f"Both mode: Found {len(detections)} cavities")
            for i, detection in enumerate(detections):
                logger.info(f"Processing detection {i}: bbox={detection['bbox']}, conf={detection['confidence']}")
                mask = inference_system.segment_cavity_unet(image_normalized_color, detection['bbox'])
                logger.info(f"Generated mask shape: {mask.shape if hasattr(mask, 'shape') else 'no shape'}")
                segmentations.append({
                    'detection_idx': i,
                    'mask': mask.tolist() if isinstance(mask, np.ndarray) else mask
                })

            # Draw results
            output_image = original.copy()
            for i, detection in enumerate(detections):
                x1, y1, x2, y2 = detection['bbox']
                conf = detection['confidence']
                cv2.rectangle(output_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                label = f"Cavity {i+1}"
                cv2.putText(output_image, label, (x1, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
        # Save result image to file for later use in PDF
        result_filename = secure_filename(f"result_{datetime.now().timestamp()}_{filename}")
        result_filepath = os.path.join(app.config['UPLOAD_FOLDER'], result_filename)
        cv2.imwrite(result_filepath, output_image)
        
        # Convert to base64
        ret, buffer = cv2.imencode('.jpg', output_image)
        image_base64 = base64.b64encode(buffer).decode('utf-8')
    
        patient_payload = {
            'name': request.form.get('patient_name', ''),
            'birth_date': request.form.get('patient_birth_date', ''),
            'age': request.form.get('patient_age', ''),
            'gender': request.form.get('patient_gender', ''),
            'phone': request.form.get('patient_phone', ''),
            'address': request.form.get('patient_address', '')
        }

        patient_record = storage_service.create_or_get_patient(patient_payload)
        confidence_values = [float(det.get('confidence', 0.0)) for det in detections]
        confidence_avg = round((sum(confidence_values) / len(confidence_values)) * 100, 2) if confidence_values else 0.0
        analysis_record = storage_service.create_analysis({
            'patient_id': patient_record.get('patient_id', ''),
            'patient_name': patient_record.get('name', ''),
            'birth_date': patient_record.get('birth_date', ''),
            'gender': patient_record.get('gender', ''),
            'phone': patient_record.get('phone', ''),
            'address': patient_record.get('address', ''),
            'exam_date': request.form.get('exam_date', ''),
            'filename': filename,
            'mode': mode,
            'cavities': len(detections),
            'confidence_avg': confidence_avg,
            'detections': [
                {
                    'id': i,
                    'bbox': list(map(int, det['bbox'])),
                    'confidence': float(det.get('confidence', 0.0))
                }
                for i, det in enumerate(detections)
            ],
            'segmentations_count': len(segmentations),
            'original_image_path': filepath,
            'result_image_path': result_filepath
        })

        # Prepare response
        response_data = {
            'success': True,
            'patient_id': patient_record.get('patient_id', ''),
            'analysis_id': analysis_record.get('analysis_id', ''),
            'num_cavities': len(detections),
            'confidence_avg': confidence_avg,
            'detections': [
                {
                    'id': i,
                    'bbox': list(map(int, det['bbox'])),
                    'confidence': float(det.get('confidence', 0.0))
                }
                for i, det in enumerate(detections)
            ],
            'segmentations': segmentations,
            'segmentations_count': len(segmentations),
            'result_image': f"data:image/jpeg;base64,{image_base64}",
            'original_image': f"data:image/jpeg;base64,{base64.b64encode(cv2.imencode('.jpg', original)[1]).decode('utf-8')}",
            'original_image_path': filepath,
            'result_image_path': result_filepath,
            'patient_data': patient_record,
            'timestamp': datetime.now().isoformat()
        }
    
        logger.info(f"Prediction completed. Found {len(detections)} cavities")
    
        # Save result to database - DISABLED
        # patient_id = request.form.get('patient_id')
        # if patient_id and mongo_connected:
        #     result_data = {
        #         'patient_id': patient_id,
        #         'filename': filename,
        #         'mode': mode,
        #         'num_cavities': len(detections),
        #         'detections': detections,
        #         'segmentations_count': len(segmentations),
        #         'created_at': datetime.now().isoformat()
        #     }
        #     results_collection.insert_one(result_data)
        #     logger.info(f"Saved result for patient {patient_id}")
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    return jsonify({
        'device': DEVICE,
        'max_file_size_mb': MAX_FILE_SIZE / (1024 * 1024),
        'allowed_extensions': list(ALLOWED_EXTENSIONS),
        'model_initialized': model_initialized
    })


@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get model information"""
    if not model_initialized:
        return jsonify({'error': 'Models not initialized'}), 503
    
    info = {
        'status': 'loaded',
        'device': DEVICE
    }
    
    return jsonify(info)


# Error handlers
@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({'error': f'File too large. Max size: {MAX_FILE_SIZE / (1024*1024):.0f}MB'}), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/patients', methods=['GET'])
@api_login_required
def list_patients():
    return jsonify({'patients': storage_service.list_patients()})


@app.route('/api/patients/<patient_id>', methods=['GET'])
@api_login_required
def get_patient(patient_id):
    patient = storage_service.get_patient(patient_id)
    if patient is None:
        return jsonify({'error': 'Patient not found'}), 404
    return jsonify(patient)


@app.route('/api/analyses', methods=['GET'])
@api_login_required
def list_analyses():
    patient_id = request.args.get('patient_id')
    return jsonify({'analyses': storage_service.list_analyses(patient_id=patient_id)})


@app.route('/api/generate_report', methods=['POST'])
@api_login_required
def generate_report():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        report_filename, report_path = PDFReportService.generate_report(data)
        analysis_id = data.get('analysis_id')
        if analysis_id:
            storage_service.update_analysis_report(
                analysis_id=analysis_id,
                report_filename=report_filename,
                report_path=str(report_path)
            )

        return jsonify({
            'success': True,
            'report_filename': report_filename,
            'report_url': f"/api/reports/{report_filename}"
        })
        
        print("DEBUG: Received report data:", data)
        print("DEBUG: Current working directory:", os.getcwd())
        
        name = data.get("name", "")
        birth = data.get("birth_date", "")
        gender = data.get("gender", "")
        phone = data.get("phone", "")
        address = data.get("address", "")

        print("DEBUG: Starting PDF generation")
        print(f"DEBUG: Patient name = '{name}', birth = '{birth}', gender = '{gender}'")

        # Create PDF
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        # Title
        c.setFont(FONT_NAME, 18)
        c.drawString(50, height - 50, "BÁO CÁO KHÁM SÂU RĂNG")
        c.setFont(FONT_NAME, 12)
        c.drawString(50, height - 70, f"Ngày tạo: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

        y = height - 100

        # Patient Information
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Thông Tin Bệnh Nhân")
        y -= 20
        c.setFont(FONT_NAME, 10)
        
        # Debug: print values before drawing
        name_val = str(data.get('name', ''))
        birth_val = str(data.get('birth_date', ''))
        gender_val = str(data.get('gender', ''))
        phone_val = str(data.get('phone', ''))
        address_val = str(data.get('address', ''))
        exam_date_val = str(data.get('exam_date', ''))
        
        print(f"DEBUG: Values to draw - name='{name_val}', birth='{birth_val}', gender='{gender_val}'")
        
        c.drawString(50, y, f"Họ tên: {name_val}")
        y -= 15
        c.drawString(50, y, f"Ngày sinh: {birth_val}")
        y -= 15
        c.drawString(50, y, f"Giới tính: {gender_val}")
        y -= 15
        c.drawString(50, y, f"Số điện thoại: {phone_val}")
        y -= 15
        c.drawString(50, y, f"Địa chỉ: {address_val}")
        y -= 15
        c.drawString(50, y, f"Ngày khám: {exam_date_val}")
        y -= 30

        # Images - resolve paths relative to project root
        original_path = data.get('original_image_path', '')
        result_path = data.get('result_image_path', '')
        
        # Make paths absolute if they're relative
        if original_path and not os.path.isabs(original_path):
            original_path = os.path.join(str(PROJECT_ROOT), original_path)
        if result_path and not os.path.isabs(result_path):
            result_path = os.path.join(str(PROJECT_ROOT), result_path)
        
        print(f"DEBUG: Original image path (resolved): {original_path}, exists: {os.path.exists(original_path)}")
        print(f"DEBUG: Result image path (resolved): {result_path}, exists: {os.path.exists(result_path)}")

        if original_path and os.path.exists(original_path):
            c.setFont(FONT_NAME, 12)
            c.drawString(50, y, "Ảnh X-ray Gốc")
            y -= 15
            try:
                c.drawImage(original_path, 50, y - 200, width=200, height=200)
                y -= 220
            except Exception as e:
                c.setFont(FONT_NAME, 10)
                c.drawString(50, y, f"Lỗi hiển thị ảnh gốc: {str(e)}")
                print(f"DEBUG: Error drawing original image: {e}")
                y -= 15

        if result_path and os.path.exists(result_path):
            c.setFont(FONT_NAME, 12)
            c.drawString(300, y + 185, "Ảnh Kết Quả Phân Tích")
            try:
                c.drawImage(result_path, 300, y - 200, width=200, height=200)
                y -= 220
            except Exception as e:
                c.setFont(FONT_NAME, 10)
                c.drawString(300, y + 185, f"Lỗi hiển thị ảnh kết quả: {str(e)}")
                print(f"DEBUG: Error drawing result image: {e}")
                y -= 15

        y -= 30

        # Statistics
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Thống Kê")
        y -= 20
        c.setFont(FONT_NAME, 10)
        c.drawString(50, y, f"Số sâu phát hiện: {str(data.get('cavities', 0))}")
        y -= 15
        c.drawString(50, y, f"Độ tin cậy trung bình: {str(data.get('confidence_avg', 0))}%")
        y -= 15
        c.drawString(50, y, f"Thời gian xử lý: {str(data.get('processing_time', ''))}")
        y -= 30

        # Detection Details
        detections = data.get('detections', [])
        if detections:
            c.setFont(FONT_NAME, 14)
            c.drawString(50, y, "Chi Tiết Sâu Răng Phát Hiện")
            y -= 20
            c.setFont(FONT_NAME, 10)
            for det in detections:
                det_id = det.get('id', '')
                bbox = det.get('bbox', [])
                confidence = det.get('confidence', 0)
                c.drawString(50, y, f"Sâu #{det_id}")
                y -= 12
                if len(bbox) == 4:
                    c.drawString(70, y, f"Vị trí: X [{bbox[0]} - {bbox[2]}], Y [{bbox[1]} - {bbox[3]}]")
                else:
                    c.drawString(70, y, f"Vị trí: {bbox}")
                y -= 12
                c.drawString(70, y, f"Độ tin cậy: {confidence}%")
                y -= 20

        y -= 30

        # Recommendations
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Khuyến Cáo")
        y -= 20
        c.setFont(FONT_NAME, 10)
        recommendations = [
            "• Thực hiện kiểm tra và điều trị sâu răng sớm",
            "• Vệ sinh răng miệng sạch sẽ hàng ngày",
            "• Hạn chế thực phẩm chứa nhiều đường",
            "• Tái khám định kỳ 3–6 tháng"
        ]
        for rec in recommendations:
            c.drawString(50, y, rec)
            y -= 12

        y -= 30

        # Conclusion
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Kết Luận")
        y -= 20
        c.setFont(FONT_NAME, 10)
        num_cavities = data.get('cavities', 0)
        if num_cavities == 0:
            conclusion = "Không phát hiện sâu răng. Khuyến nghị duy trì chế độ chăm sóc răng miệng hiện tại."
        elif num_cavities < 3:
            conclusion = f"Phát hiện {num_cavities} vị trí nghi ngờ sâu răng. Cần theo dõi và điều trị sớm."
        else:
            conclusion = f"Phát hiện {num_cavities} vị trí sâu răng. Khuyến nghị điều trị chuyên khoa ngay lập tức."
        c.drawString(50, y, conclusion)
        y -= 20

        # Footer with generation date
        c.setFont(FONT_NAME, 8)
        c.drawString(50, 30, f"Báo cáo được tạo bởi DentalCare Pro - {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

        print("DEBUG: About to save PDF")
        c.save()
        buffer.seek(0)

        print("DEBUG: PDF saved, buffer size:", len(buffer.getvalue()))

        return send_file(
            buffer,
            as_attachment=True,
            download_name="dental_report.pdf",
            mimetype="application/pdf"
        )

    except Exception as e:
        print("PDF ERROR:", str(e))
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Không thể tạo báo cáo PDF: {str(e)}"}), 500
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Thông Tin Bệnh Nhân")
        y -= 20
        c.setFont(FONT_NAME, 10)
        c.drawString(50, y, f"Họ tên: {str(data.get('name', ''))}")
        y -= 15
        c.drawString(50, y, f"Ngày sinh: {str(data.get('birth_date', ''))}")
        y -= 15
        c.drawString(50, y, f"Giới tính: {str(data.get('gender', ''))}")
        y -= 15
        c.drawString(50, y, f"Số điện thoại: {str(data.get('phone', ''))}")
        y -= 15
        c.drawString(50, y, f"Địa chỉ: {str(data.get('address', ''))}")
        y -= 15
        c.drawString(50, y, f"Ngày khám: {str(data.get('exam_date', ''))}")
        y -= 30

        # Images
        original_path = data.get('original_image_path', '')
        result_path = data.get('result_image_path', '')

        if original_path and os.path.exists(original_path):
            c.setFont(FONT_NAME, 12)
            c.drawString(50, y, "Ảnh X-ray Gốc")
            y -= 15
            try:
                c.drawImage(original_path, 50, y - 200, width=200, height=200)
                y -= 220
            except Exception as e:
                c.setFont(FONT_NAME, 10)
                c.drawString(50, y, f"Lỗi hiển thị ảnh gốc: {str(e)}")
                y -= 15

        if result_path and os.path.exists(result_path):
            c.setFont(FONT_NAME, 12)
            c.drawString(300, y + 185, "Ảnh Kết Quả Phân Tích")
            try:
                c.drawImage(result_path, 300, y - 200, width=200, height=200)
                y -= 220
            except Exception as e:
                c.setFont(FONT_NAME, 10)
                c.drawString(300, y + 185, f"Lỗi hiển thị ảnh kết quả: {str(e)}")
                y -= 15

        y -= 30

        # Statistics
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Thống Kê")
        y -= 20
        c.setFont(FONT_NAME, 10)
        c.drawString(50, y, f"Số sâu phát hiện: {str(data.get('cavities', 0))}")
        y -= 15
        c.drawString(50, y, f"Độ tin cậy trung bình: {str(data.get('confidence_avg', 0))}%")
        y -= 15
        c.drawString(50, y, f"Thời gian xử lý: {str(data.get('processing_time', ''))}")
        y -= 30

        # Detection Details
        detections = data.get('detections', [])
        if detections:
            c.setFont(FONT_NAME, 14)
            c.drawString(50, y, "Chi Tiết Sâu Răng Phát Hiện")
            y -= 20
            c.setFont(FONT_NAME, 10)
            for det in detections:
                det_id = det.get('id', '')
                bbox = det.get('bbox', [])
                confidence = det.get('confidence', 0)
                c.drawString(50, y, f"Sâu #{det_id}")
                y -= 12
                if len(bbox) == 4:
                    c.drawString(70, y, f"Vị trí: X [{bbox[0]} - {bbox[2]}], Y [{bbox[1]} - {bbox[3]}]")
                else:
                    c.drawString(70, y, f"Vị trí: {bbox}")
                y -= 12
                c.drawString(70, y, f"Độ tin cậy: {confidence}%")
                y -= 20

        y -= 30

        # Recommendations
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Khuyến Cáo")
        y -= 20
        c.setFont(FONT_NAME, 10)
        recommendations = [
            "• Thực hiện kiểm tra và điều trị sâu răng sớm",
            "• Vệ sinh răng miệng sạch sẽ hàng ngày",
            "• Hạn chế thực phẩm chứa nhiều đường",
            "• Tái khám định kỳ 3–6 tháng"
        ]
        for rec in recommendations:
            c.drawString(50, y, rec)
            y -= 12

        # Footer with generation date
        # Conclusion
        c.setFont(FONT_NAME, 14)
        c.drawString(50, y, "Kết Luận")
        y -= 20
        c.setFont(FONT_NAME, 10)
        num_cavities = data.get('cavities', 0)
        if num_cavities == 0:
            conclusion = "Không phát hiện sâu răng. Khuyến nghị duy trì chế độ chăm sóc răng miệng hiện tại."
        elif num_cavities < 3:
            conclusion = f"Phát hiện {num_cavities} vị trí nghi ngờ sâu răng. Cần theo dõi và điều trị sớm."
        else:
            conclusion = f"Phát hiện {num_cavities} vị trí sâu răng. Khuyến nghị điều trị chuyên khoa ngay lập tức."
        c.drawString(50, y, conclusion)
        y -= 20

        # Footer with generation date
        c.setFont(FONT_NAME, 8)
        c.drawString(50, 30, f"Báo cáo được tạo bởi DentalCare Pro - {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

        print("DEBUG: About to save PDF")

        # Save PDF
        c.save()
        buffer.seek(0)

        print("DEBUG: PDF saved, buffer size:", len(buffer.getvalue()))

        return send_file(
            buffer,
            as_attachment=True,
            download_name="dental_report.pdf",
            mimetype="application/pdf"
        )

    except Exception as e:
        print("PDF ERROR:", e)
        return {"error": "Không thể tạo báo cáo PDF"}, 500


@app.route('/api/generate_report_html', methods=['POST'])
@api_login_required
def generate_report_html():
    """Generate printable HTML report to match the Hugging Face flow."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        report_filename, report_path = PDFReportService.generate_report(data)
        analysis_id = data.get('analysis_id')
        if analysis_id:
            storage_service.update_analysis_report(
                analysis_id=analysis_id,
                report_filename=report_filename,
                report_path=str(report_path)
            )
        logger.info("Generated local HTML report at %s", report_path)

        return jsonify({
            'success': True,
            'report_filename': report_filename,
            'report_url': f"/api/reports/{report_filename}"
        })
    except Exception as e:
        logger.exception("Failed to generate local HTML report")
        return jsonify({'error': f'KhÃ´ng thá»ƒ táº¡o bÃ¡o cÃ¡o: {str(e)}'}), 500


@app.route('/api/reports/<path:filename>', methods=['GET'])
@api_login_required
def get_report_file(filename):
    return send_from_directory(str(REPORTS_FOLDER), filename, as_attachment=False)


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )
