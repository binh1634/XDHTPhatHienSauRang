"""
Prediction API routes
"""

import os
import cv2
import numpy as np
import base64
from io import BytesIO
from datetime import datetime
from time import perf_counter
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from backend.utils import allowed_file, normalize_image, UPLOAD_FOLDER
from backend.services import inference_service, storage_service
from backend.routes.auth import api_login_required
import logging

logger = logging.getLogger(__name__)

predict_bp = Blueprint('predict', __name__, url_prefix='/api')


@predict_bp.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'model_initialized': inference_service.model_initialized,
        'timestamp': datetime.now().isoformat()
    })


@predict_bp.route('/predict', methods=['POST'])
@api_login_required
def predict():
    """
    Predict cavities in X-ray image
    
    Expects:
        - file: Image file
        - mode: 'yolo', 'unet', or 'both' (default: 'both')
        - patient_name: (optional)
        - patient_age: (optional)
        - patient_gender: (optional)
        - patient_phone: (optional)
        - patient_address: (optional)
    """
    try:
        logger.info("Predict API called")
        request_started = perf_counter()
        
        # Initialize models if needed
        if not inference_service.model_initialized:
            inference_service.initialize()
        
        if not inference_service.model_initialized:
            return jsonify({
                'error': 'Models not initialized. Model files not found.'
            }), 503
        
        # Check file
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Save file
        filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
        filepath = os.path.join(str(UPLOAD_FOLDER), filename)
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        file.save(filepath)
        
        logger.info(f"Processing file: {filename}")
        
        # Read image in color mode
        image = cv2.imread(filepath, cv2.IMREAD_COLOR)
        if image is None:
            return jsonify({'error': 'Failed to read image'}), 400
        
        original = image.copy()
        
        # Get mode
        mode = request.form.get('mode', 'both').lower()
        if mode not in ['yolo', 'unet', 'both']:
            mode = 'both'
        
        # Run inference
        result = inference_service.detect_cavities(image, mode=mode)
        detections = result['detections']
        segmentations = result['segmentations']
        processing_time_ms = round((perf_counter() - request_started) * 1000)
        
        logger.info(f"Found {len(detections)} cavities")
        
        # Draw results
        output_image = original.copy()
        for i, detection in enumerate(detections):
            x1, y1, x2, y2 = detection['bbox']
            cv2.rectangle(output_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f"Cavity {i+1}"
            cv2.putText(output_image, label, (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Convert to base64
        ret, buffer = cv2.imencode('.jpg', output_image)
        result_image_base64 = base64.b64encode(buffer).decode('utf-8')

        ret, buffer_orig = cv2.imencode('.jpg', original)
        original_image_base64 = base64.b64encode(buffer_orig).decode('utf-8')

        result_filename = secure_filename(f"result_{filename.rsplit('.', 1)[0]}.jpg")
        result_filepath = os.path.join(str(UPLOAD_FOLDER), result_filename)
        cv2.imwrite(result_filepath, output_image)

        birth_date = request.form.get('patient_birth_date', '')
        patient_data = {
            'name': request.form.get('patient_name', ''),
            'birth_date': birth_date,
            'age': request.form.get('patient_age', ''),
            'gender': request.form.get('patient_gender', ''),
            'phone': request.form.get('patient_phone', ''),
            'address': request.form.get('patient_address', '')
        }

        patient_record = storage_service.create_or_get_patient(patient_data)
        confidence_avg = 0.0
        if detections:
            confidence_avg = round(
                sum(float(det.get('confidence', 0.0)) for det in detections) / len(detections) * 100,
                1
            )
        analysis_record = storage_service.create_analysis({
            'patient_id': patient_record['patient_id'],
            'patient_name': patient_record.get('name', ''),
            'cavities': len(detections),
            'confidence_avg': confidence_avg,
            'processing_time': processing_time_ms,
            'mode': mode,
            'original_image_path': filepath,
            'result_image_path': result_filepath,
            'detections': [
                {
                    'id': i + 1,
                    'bbox': list(map(int, det['bbox'])),
                    'confidence': round(float(det.get('confidence', 0.0)) * 100, 1)
                }
                for i, det in enumerate(detections)
            ]
        })

        # Prepare response
        response_data = {
            'success': True,
            'patient_id': patient_record['patient_id'],
            'analysis_id': analysis_record['analysis_id'],
            'num_cavities': len(detections),
            'detections': [
                {
                    'id': i + 1,
                    'bbox': list(map(int, det['bbox'])),
                    'confidence': float(det.get('confidence', 0.0))
                }
                for i, det in enumerate(detections)
            ],
            'segmentations': segmentations,
            'segmentations_count': len(segmentations),
            'result_image': f"data:image/jpeg;base64,{result_image_base64}",
            'original_image': f"data:image/jpeg;base64,{original_image_base64}",
            'original_image_path': filepath,
            'result_image_path': result_filepath,
            'patient_data': patient_record,
            'confidence_avg': confidence_avg,
            'processing_time_ms': processing_time_ms,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500


@predict_bp.route('/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    from backend.utils import MAX_FILE_SIZE, ALLOWED_EXTENSIONS
    return jsonify({
        'max_file_size_mb': MAX_FILE_SIZE / (1024 * 1024),
        'allowed_extensions': list(ALLOWED_EXTENSIONS),
        'model_initialized': inference_service.model_initialized
    })
