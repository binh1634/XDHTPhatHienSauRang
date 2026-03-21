"""
PDF Report Generation routes
"""

from flask import Blueprint, request, jsonify, send_file
from backend.services import PDFReportService
from backend.routes.auth import api_login_required
import logging

logger = logging.getLogger(__name__)

report_bp = Blueprint('report', __name__, url_prefix='/api')


@report_bp.route('/generate_report', methods=['POST'])
@api_login_required
def generate_report():
    """
    Generate PDF report
    
    Expects JSON with:
        - name: Patient name
        - birth_date: Birth date
        - gender: Gender
        - phone: Phone number
        - address: Address
        - exam_date: Examination date
        - original_image_path: Path to original image
        - result_image_path: Path to result image
        - cavities: Number of cavities
        - confidence_avg: Average confidence
        - processing_time: Processing time
        - detections: List of detections
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        logger.info("Generating PDF report")
        
        # Generate PDF
        pdf_buffer = PDFReportService.generate_report(data)
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name="dental_report.pdf",
            mimetype="application/pdf"
        )
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': f'Report generation failed: {str(e)}'}), 500
