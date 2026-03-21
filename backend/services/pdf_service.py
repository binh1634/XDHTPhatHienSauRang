"""
PDF Report Generation Service
"""

import os
from io import BytesIO
from datetime import datetime
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import inch

import logging

logger = logging.getLogger(__name__)

# Font configuration
FONT_NAME = 'Helvetica'  # Fallback font

try:
    # Try to load DejaVu font for Vietnamese support
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    font_path = PROJECT_ROOT / "backend" / "fonts" / "DejaVuSans.ttf"
    if font_path.exists():
        pdfmetrics.registerFont(TTFont('DejaVu', str(font_path)))
        FONT_NAME = 'DejaVu'
        logger.info(f"DejaVu font loaded from {font_path}")
    else:
        logger.warning(f"DejaVu font not found at {font_path}, using Helvetica")
except Exception as e:
    logger.warning(f"Could not load DejaVu font: {e}, using Helvetica")


class PDFReportService:
    """Service for generating PDF reports"""
    
    @staticmethod
    def generate_report(report_data):
        """
        Generate PDF report with patient and analysis data
        
        Args:
            report_data: Dictionary with:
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
                - detections: List of detection details
        
        Returns:
            BytesIO buffer with PDF content
        """
        try:
            buffer = BytesIO()
            c = canvas.Canvas(buffer, pagesize=A4)
            width, height = A4
            
            # Title
            c.setFont(FONT_NAME, 18)
            c.drawString(50, height - 50, "BAO CAO KHAM SAU RANG")
            c.setFont(FONT_NAME, 12)
            c.drawString(50, height - 70, f"Ngay tao: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
            
            y = height - 100
            
            # Patient Information
            c.setFont(FONT_NAME, 14)
            c.drawString(50, y, "Thong Tin Benh Nhan")
            y -= 20
            c.setFont(FONT_NAME, 10)
            c.drawString(50, y, f"Ho ten: {report_data.get('name', '')}")
            y -= 15
            c.drawString(50, y, f"Ngay sinh: {report_data.get('birth_date', '')}")
            y -= 15
            c.drawString(50, y, f"Gioi tinh: {report_data.get('gender', '')}")
            y -= 15
            c.drawString(50, y, f"So dien thoai: {report_data.get('phone', '')}")
            y -= 15
            c.drawString(50, y, f"Dia chi: {report_data.get('address', '')}")
            y -= 15
            c.drawString(50, y, f"Ngay kham: {report_data.get('exam_date', '')}")
            y -= 30
            
            # Images
            original_path = report_data.get('original_image_path', '')
            result_path = report_data.get('result_image_path', '')
            
            if original_path and os.path.exists(original_path):
                c.setFont(FONT_NAME, 12)
                c.drawString(50, y, "Anh X-ray Goc")
                y -= 15
                try:
                    c.drawImage(original_path, 50, y - 200, width=200, height=200)
                    y -= 220
                except Exception as e:
                    c.setFont(FONT_NAME, 10)
                    c.drawString(50, y, f"Loi hien thi anh goc: {str(e)}")
                    y -= 15
            
            if result_path and os.path.exists(result_path):
                c.setFont(FONT_NAME, 12)
                c.drawString(300, y + 185, "Anh Ket Qua Phan Tich")
                try:
                    c.drawImage(result_path, 300, y - 200, width=200, height=200)
                    y -= 220
                except Exception as e:
                    c.setFont(FONT_NAME, 10)
                    c.drawString(300, y + 185, f"Loi hien thi anh ket qua: {str(e)}")
                    y -= 15
            
            y -= 30
            
            # Statistics
            c.setFont(FONT_NAME, 14)
            c.drawString(50, y, "Thong Ke")
            y -= 20
            c.setFont(FONT_NAME, 10)
            c.drawString(50, y, f"So sau phat hien: {report_data.get('cavities', 0)}")
            y -= 15
            c.drawString(50, y, f"Do tin cay trung binh: {report_data.get('confidence_avg', 0)}%")
            y -= 15
            c.drawString(50, y, f"Thoi gian xu ly: {report_data.get('processing_time', '')}")
            y -= 30
            
            # Detection Details
            detections = report_data.get('detections', [])
            if detections:
                c.setFont(FONT_NAME, 14)
                c.drawString(50, y, "Chi Tiet Sau Rang Phat Hien")
                y -= 20
                c.setFont(FONT_NAME, 10)
                for det in detections:
                    det_id = det.get('id', '')
                    bbox = det.get('bbox', [])
                    confidence = det.get('confidence', 0)
                    
                    c.drawString(50, y, f"Sau #{det_id}")
                    y -= 12
                    if len(bbox) == 4:
                        c.drawString(70, y, f"Vi tri: X [{bbox[0]} - {bbox[2]}], Y [{bbox[1]} - {bbox[3]}]")
                    else:
                        c.drawString(70, y, f"Vi tri: {bbox}")
                    y -= 12
                    c.drawString(70, y, f"Do tin cay: {confidence}%")
                    y -= 20
            
            y -= 30
            
            # Recommendations
            c.setFont(FONT_NAME, 14)
            c.drawString(50, y, "Khuyen Cao")
            y -= 20
            c.setFont(FONT_NAME, 10)
            recommendations = [
                "* Thuc hien kiem tra va dieu tri sau rang som",
                "* Ve sinh rang mieng sach se hang ngay",
                "* Han che thuc pham chua nhieu duong",
                "* Tai kham dinh ky 3-6 thang"
            ]
            for rec in recommendations:
                c.drawString(50, y, rec)
                y -= 12
            
            y -= 30
            
            # Conclusion
            c.setFont(FONT_NAME, 14)
            c.drawString(50, y, "Ket Luan")
            y -= 20
            c.setFont(FONT_NAME, 10)
            num_cavities = report_data.get('cavities', 0)
            if num_cavities == 0:
                conclusion = "Khong phat hien sau rang. Khuyen nghi duy tri che do cham soc rang mieng hien tai."
            elif num_cavities < 3:
                conclusion = f"Phat hien {num_cavities} vi tri nghi ngo sau rang. Can theo doi va dieu tri som."
            else:
                conclusion = f"Phat hien {num_cavities} vi tri sau rang. Khuyen nghi dieu tri chuyen khoa ngay lap tuc."
            
            c.drawString(50, y, conclusion)
            y -= 20
            
            # Footer
            c.setFont(FONT_NAME, 8)
            c.drawString(50, 30, f"Bao cao duoc tao boi DentalCare Pro - {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            
            c.save()
            buffer.seek(0)
            
            logger.info("PDF report generated successfully")
            return buffer
            
        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            raise
