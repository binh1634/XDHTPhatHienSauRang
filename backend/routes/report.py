"""PDF report generation routes."""

from flask import Blueprint, request, jsonify, send_file, send_from_directory
from backend.services import PDFReportService, storage_service
from backend.routes.auth import api_login_required
from backend.utils import REPORTS_FOLDER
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
        
        # Generate and save PDF
        pdf_buffer, report_filename, report_path = PDFReportService.generate_report(data)

        analysis_id = data.get('analysis_id')
        if analysis_id:
            storage_service.update_analysis_report(
                analysis_id=analysis_id,
                report_filename=report_filename,
                report_path=str(report_path)
            )

        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=report_filename,
            mimetype="application/pdf"
        )
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': f'Report generation failed: {str(e)}'}), 500


@report_bp.route('/reports/<path:filename>', methods=['GET'])
@api_login_required
def get_report_file(filename):
    return send_from_directory(str(REPORTS_FOLDER), filename, as_attachment=False)
