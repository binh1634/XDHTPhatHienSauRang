"""
Flask backend for dental cavity detection web application
Simple version without heavy dependencies
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
from werkzeug.utils import secure_filename
from pathlib import Path
import logging
from datetime import datetime
import json

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Flask app configuration
app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

UPLOAD_FOLDER = 'app/uploads'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create upload folder
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)

# Global variables
inference_system = None
model_initialized = False
model_weights = {'yolo': None, 'unet': None}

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
        from src.inference import DentalCavityInference
        
        logger.info("Initializing models...")
        logger.info(f"YOLO weights: {yolo_weights}")
        logger.info(f"UNet weights: {unet_weights}")
        logger.info(f"Device: {DEVICE}")
        
        inference_system = DentalCavityInference(
            yolo_weights=yolo_weights,
            unet_weights=unet_weights,
            device=DEVICE
        )
        model_initialized = True
        model_weights['yolo'] = yolo_weights
        model_weights['unet'] = unet_weights
        logger.info("Models initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize models: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        model_initialized = False
        return False


def ensure_models_initialized():
    """Lazy load models if not already initialized"""
    print("DEBUG: ensure_models_initialized called")
    global model_initialized
    if not model_initialized:
        print("DEBUG: Models not initialized, loading...")
        # Get project root directory
        project_root = Path(__file__).parent.parent
        yolo_weights = project_root / "models" / "yolo_weights.pt"
        unet_weights = project_root / "models" / "unet_dental.pth"
        
        print(f"DEBUG: YOLO path: {yolo_weights}, exists: {yolo_weights.exists()}")
        print(f"DEBUG: UNet path: {unet_weights}, exists: {unet_weights.exists()}")
        
        yolo_path = str(yolo_weights) if yolo_weights.exists() else None
        unet_path = str(unet_weights) if unet_weights.exists() else None
        
        print(f"DEBUG: yolo_path: {yolo_path}")
        print(f"DEBUG: unet_path: {unet_path}")
        
        if yolo_path:
            print("DEBUG: Calling init_models")
            init_models(yolo_path, unet_path)
        else:
            print("DEBUG: YOLO weights not found")
    else:
        print("DEBUG: Models already initialized")
    return model_initialized


# ============================================================
# ROUTES
# ============================================================

@app.route('/')
def index():
    """Home page"""
    return render_template('home.html', device=DEVICE, model_initialized=model_initialized)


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
def predict():
    """
    Predict cavities in X-ray image
    """
    try:
        print("DEBUG: predict() called")
        
        # Try to initialize models if not already done
        ensure_models_initialized()
        
        print(f"DEBUG: model_initialized = {model_initialized}")
        
        if not model_initialized:
        return jsonify({'error': 'Models not found. Please ensure model files exist in models/ directory.'}), 503
        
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
        
        # Normalize (use grayscale version for UNet, but YOLO will use BGR)
        image_normalized = normalize_image(image_gray)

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
        h, w = image_normalized.shape[:2]
        # Use full-image bbox
        full_bbox = (0, 0, w, h)
        mask = inference_system.segment_cavity_unet(image_normalized, full_bbox)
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
        mask = inference_system.segment_cavity_unet(image_normalized, detection['bbox'])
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
    
    # Convert to base64
        ret, buffer = cv2.imencode('.jpg', output_image)
        image_base64 = base64.b64encode(buffer).decode('utf-8')
    
    # Prepare response
        response_data = {
        'success': True,
        'num_cavities': len(detections),
        'detections': [
        {
        'id': i,
        'bbox': list(map(int, det['bbox'])),
        'confidence': float(det.get('confidence', 0.0))
        }
        for i, det in enumerate(detections)
        ],
        'segmentations_count': len(segmentations),
        'result_image': f"data:image/jpeg;base64,{image_base64}",
        'original_image': f"data:image/jpeg;base64,{base64.b64encode(cv2.imencode('.jpg', original)[1]).decode('utf-8')}",
        'patient_data': {
        'name': request.form.get('patient_name', ''),
        'age': request.form.get('patient_age', ''),
        'gender': request.form.get('patient_gender', ''),
        'phone': request.form.get('patient_phone', ''),
        'address': request.form.get('patient_address', '')
        },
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


@app.route('/api/generate_report', methods=['POST'])
def generate_report():
    """
    Generate PDF report with patient info, analysis date, images, and results
    """
    try:
        from fpdf import FPDF
        import base64
        import io
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        patient_data = data.get('patient_data', {})
        detections = data.get('detections', [])
        num_cavities = data.get('num_cavities', 0)
        original_image_b64 = data.get('original_image', '').replace('data:image/jpeg;base64,', '')
        result_image_b64 = data.get('result_image', '').replace('data:image/jpeg;base64,', '')
        timestamp = data.get('timestamp', datetime.now().isoformat())
        
        # Create PDF
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'BÁO CÁO PHÂN TÍCH SÂU RĂNG', 0, 1, 'C')
        pdf.ln(10)
        
        # Patient Information
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'THÔNG TIN BỆNH NHÂN', 0, 1, 'L')
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 8, f'Họ và tên: {patient_data.get("name", "N/A")}', 0, 1)
        pdf.cell(0, 8, f'Tuổi: {patient_data.get("age", "N/A")}', 0, 1)
        pdf.cell(0, 8, f'Giới tính: {patient_data.get("gender", "N/A")}', 0, 1)
        pdf.cell(0, 8, f'Số điện thoại: {patient_data.get("phone", "N/A")}', 0, 1)
        pdf.cell(0, 8, f'Địa chỉ: {patient_data.get("address", "N/A")}', 0, 1)
        pdf.ln(5)
        
        # Analysis Date
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'THÔNG TIN PHÂN TÍCH', 0, 1, 'L')
        pdf.set_font('Arial', '', 10)
        analysis_date = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).strftime('%d/%m/%Y %H:%M:%S')
        pdf.cell(0, 8, f'Ngày phân tích: {analysis_date}', 0, 1)
        pdf.ln(5)
        
        # Results Summary
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'KẾT QUẢ PHÂN TÍCH', 0, 1, 'L')
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 8, f'Số lượng sâu phát hiện: {num_cavities}', 0, 1)
        
        if detections:
            pdf.ln(5)
            pdf.set_font('Arial', 'B', 10)
            pdf.cell(0, 8, 'Chi tiết các vị trí sâu:', 0, 1)
            pdf.set_font('Arial', '', 9)
            for i, det in enumerate(detections):
                conf = det.get('confidence', 0) * 100
                bbox = det.get('bbox', [])
                pdf.cell(0, 6, f'  - Sâu #{i+1}: Vị trí {bbox}, Độ tin cậy: {conf:.1f}%', 0, 1)
        
        pdf.ln(10)
        
        # Images
        if original_image_b64:
            # Original Image
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 10, 'ẢNH X-QUANG GỐC', 0, 1, 'L')
            try:
                img_data = base64.b64decode(original_image_b64)
                img = io.BytesIO(img_data)
                pdf.image(img, x=10, y=None, w=90)
            except Exception as e:
                pdf.set_font('Arial', '', 10)
                pdf.cell(0, 8, f'Lỗi hiển thị ảnh gốc: {str(e)}', 0, 1)
        
        pdf.ln(10)
        
        if result_image_b64:
            # Result Image
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 10, 'ẢNH KẾT QUẢ PHÂN TÍCH', 0, 1, 'L')
            try:
                img_data = base64.b64decode(result_image_b64)
                img = io.BytesIO(img_data)
                pdf.image(img, x=10, y=None, w=90)
            except Exception as e:
                pdf.set_font('Arial', '', 10)
                pdf.cell(0, 8, f'Lỗi hiển thị ảnh kết quả: {str(e)}', 0, 1)
        
        pdf.ln(10)
        
        # Recommendations
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'KHUYẾN CÁO', 0, 1, 'L')
        pdf.set_font('Arial', '', 10)
        recommendations = [
            '• Thực hiện kiểm tra và điều trị sâu răng sớm',
            '• Vệ sinh răng miệng sạch sẽ hàng ngày',
            '• Hạn chế thực phẩm chứa nhiều đường',
            '• Tái khám định kỳ 3-6 tháng',
            '• Chú ý đến các dấu hiệu đau răng hoặc nhạy cảm'
        ]
        for rec in recommendations:
            pdf.cell(0, 6, rec, 0, 1)
        
        pdf.ln(10)
        
        # Footer
        pdf.set_font('Arial', 'I', 8)
        pdf.cell(0, 8, f'Báo cáo được tạo bởi DentalCare Pro - {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}', 0, 1, 'C')
        
        # Output PDF
        pdf_output = io.BytesIO()
        pdf.output(pdf_output)
        pdf_output.seek(0)
        
        return send_file(pdf_output, 
                        mimetype='application/pdf',
                        as_attachment=True,
                        download_name=f'bao-cao-sau-rang-{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf')
        
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        return jsonify({'error': f'Failed to generate report: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )
