"""
PDF Report Generation Service
"""

from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle
)

from backend.utils import PROJECT_ROOT, REPORTS_FOLDER

import logging

logger = logging.getLogger(__name__)

FONT_NAME = "Helvetica"
FONT_NAME_BOLD = "Helvetica-Bold"

try:
    font_candidates = [
        ("ArialUnicode", PROJECT_ROOT / "app" / "arial.ttf"),
        ("DejaVuSans", PROJECT_ROOT / "backend" / "fonts" / "DejaVuSans.ttf"),
    ]
    for font_alias, font_path in font_candidates:
        if font_path.exists():
            pdfmetrics.registerFont(TTFont(font_alias, str(font_path)))
            FONT_NAME = font_alias
            FONT_NAME_BOLD = font_alias
            logger.info("Unicode PDF font loaded from %s", font_path)
            break
    else:
        logger.warning("No Unicode TTF font found for PDF generation")
except Exception as exc:
    logger.warning("Could not register Unicode PDF font: %s", exc)


class PDFReportService:
    """Service for generating PDF reports."""

    @staticmethod
    def _styles():
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name="ReportTitle",
            fontName=FONT_NAME_BOLD,
            fontSize=20,
            leading=24,
            spaceAfter=10,
            alignment=TA_LEFT
        ))
        styles.add(ParagraphStyle(
            name="SectionTitle",
            fontName=FONT_NAME_BOLD,
            fontSize=14,
            leading=18,
            spaceBefore=8,
            spaceAfter=8
        ))
        styles.add(ParagraphStyle(
            name="BodyTextVN",
            fontName=FONT_NAME,
            fontSize=10.5,
            leading=14
        ))
        styles.add(ParagraphStyle(
            name="SmallTextVN",
            fontName=FONT_NAME,
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#666666")
        ))
        return styles

    @staticmethod
    def _decode_image(image_value: str | None) -> BytesIO | None:
        if not image_value:
            return None
        if image_value.startswith("data:image"):
            _, encoded = image_value.split(",", 1)
            return BytesIO(base64.b64decode(encoded))

        path = Path(image_value)
        if path.exists():
            return BytesIO(path.read_bytes())
        return None

    @staticmethod
    def _build_image(image_value: str | None, width_cm: float = 7.8, height_cm: float = 7.8):
        image_buffer = PDFReportService._decode_image(image_value)
        if image_buffer is None:
            return Paragraph("Không có ảnh.", PDFReportService._styles()["BodyTextVN"])

        try:
            image_buffer.seek(0)
            reader = ImageReader(image_buffer)
            img_width, img_height = reader.getSize()
            aspect_ratio = img_height / float(img_width or 1)

            target_width = width_cm * cm
            target_height = min(height_cm * cm, target_width * aspect_ratio)
            image_buffer.seek(0)
            return Image(image_buffer, width=target_width, height=target_height)
        except Exception as exc:
            logger.warning("Could not embed image into PDF: %s", exc)
            return Paragraph("Không thể hiển thị ảnh trong PDF.", PDFReportService._styles()["BodyTextVN"])

    @staticmethod
    def _safe(value, fallback="--"):
        if value is None:
            return fallback
        text = str(value).strip()
        return text if text else fallback

    @staticmethod
    def generate_report(report_data):
        """Generate a report, save it to disk, and return the in-memory buffer."""
        REPORTS_FOLDER.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        analysis_id = PDFReportService._safe(report_data.get("analysis_id"), "report")
        report_filename = f"{analysis_id}_{timestamp}.pdf".replace("/", "_")
        report_path = REPORTS_FOLDER / report_filename

        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            topMargin=1.4 * cm,
            bottomMargin=1.2 * cm,
            leftMargin=1.6 * cm,
            rightMargin=1.6 * cm
        )

        styles = PDFReportService._styles()
        story = []

        story.append(Paragraph("BÁO CÁO PHÂN TÍCH SÂU RĂNG", styles["ReportTitle"]))
        story.append(Paragraph(
            f"Ngày tạo: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            styles["SmallTextVN"]
        ))
        story.append(Spacer(1, 0.3 * cm))

        patient_data = report_data.get("patient_data") or {}
        patient_rows = [
            ["Mã bệnh nhân", PDFReportService._safe(report_data.get("patient_id"))],
            ["Mã phân tích", PDFReportService._safe(report_data.get("analysis_id"))],
            ["Họ tên", PDFReportService._safe(report_data.get("name") or patient_data.get("name"))],
            ["Ngày sinh", PDFReportService._safe(report_data.get("birth_date") or patient_data.get("birth_date"))],
            ["Giới tính", PDFReportService._safe(report_data.get("gender") or patient_data.get("gender"))],
            ["Số điện thoại", PDFReportService._safe(report_data.get("phone") or patient_data.get("phone"))],
            ["Địa chỉ", PDFReportService._safe(report_data.get("address") or patient_data.get("address"))],
            ["Ngày khám", PDFReportService._safe(report_data.get("exam_date"))]
        ]

        story.append(Paragraph("Thông Tin Bệnh Nhân", styles["SectionTitle"]))
        patient_table = Table(patient_rows, colWidths=[4.0 * cm, 11.0 * cm], hAlign="LEFT")
        patient_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
            ("FONTSIZE", (0, 0), (-1, -1), 10.5),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f4f7fb")),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#243b53")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9e2ec")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 0.35 * cm))

        original_image_value = report_data.get("original_image") or report_data.get("original_image_path")
        result_image_value = report_data.get("result_image") or report_data.get("result_image_path")

        story.append(Paragraph("Hình Ảnh", styles["SectionTitle"]))
        image_table = Table([
            [
                Paragraph("Ảnh gốc", styles["BodyTextVN"]),
                Paragraph("Kết quả phân tích", styles["BodyTextVN"])
            ],
            [
                PDFReportService._build_image(original_image_value),
                PDFReportService._build_image(result_image_value)
            ]
        ], colWidths=[8.0 * cm, 8.0 * cm], hAlign="LEFT")
        image_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), FONT_NAME_BOLD),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9e2ec")),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f8fafc"))
        ]))
        story.append(image_table)
        story.append(Spacer(1, 0.35 * cm))

        detections = report_data.get("detections") or []
        confidence_avg = report_data.get("confidence_avg")
        if confidence_avg in (None, "", "--"):
            if detections:
                confidence_avg = round(
                    sum(float(det.get("confidence", 0)) for det in detections) / len(detections) * 100,
                    1
                )
            else:
                confidence_avg = 0

        stats_rows = [
            ["Số sâu phát hiện", str(report_data.get("cavities", len(detections)))],
            ["Độ tin cậy trung bình", f"{confidence_avg}%"],
            ["Thời gian xử lý", f"{PDFReportService._safe(report_data.get('processing_time'))} ms"]
        ]
        story.append(Paragraph("Thống Kê", styles["SectionTitle"]))
        stats_table = Table(stats_rows, colWidths=[6.0 * cm, 4.5 * cm], hAlign="LEFT")
        stats_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
            ("FONTSIZE", (0, 0), (-1, -1), 10.5),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9e2ec")),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f4f7fb")),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 0.35 * cm))

        story.append(Paragraph("Chi Tiết Phát Hiện", styles["SectionTitle"]))
        if detections:
            detection_rows = [["STT", "Vị trí", "Độ tin cậy"]]
            for index, det in enumerate(detections, start=1):
                bbox = det.get("bbox", [])
                if len(bbox) == 4:
                    bbox_text = f"X[{bbox[0]}-{bbox[2]}], Y[{bbox[1]}-{bbox[3]}]"
                else:
                    bbox_text = PDFReportService._safe(bbox)
                confidence = float(det.get("confidence", 0))
                if confidence <= 1:
                    confidence *= 100
                detection_rows.append([str(index), bbox_text, f"{round(confidence, 1)}%"])

            detection_table = Table(
                detection_rows,
                colWidths=[1.5 * cm, 9.8 * cm, 3.0 * cm],
                hAlign="LEFT"
            )
            detection_table.setStyle(TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eaf2ff")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9e2ec")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(detection_table)
        else:
            story.append(Paragraph("Không phát hiện vùng sâu răng nghi ngờ trong ảnh đã phân tích.", styles["BodyTextVN"]))

        story.append(Spacer(1, 0.35 * cm))
        story.append(Paragraph("Khuyến Cáo", styles["SectionTitle"]))
        recommendations = [
            "Thực hiện kiểm tra và điều trị sớm nếu có triệu chứng nghi ngờ.",
            "Vệ sinh răng miệng sạch sẽ hằng ngày và dùng chỉ nha khoa đều đặn.",
            "Hạn chế thức ăn, đồ uống chứa nhiều đường.",
            "Tái khám định kỳ 3-6 tháng hoặc theo chỉ định của bác sĩ."
        ]
        for recommendation in recommendations:
            story.append(Paragraph(f"• {recommendation}", styles["BodyTextVN"]))

        story.append(Spacer(1, 0.35 * cm))
        story.append(Paragraph("Kết Luận", styles["SectionTitle"]))
        cavities = int(report_data.get("cavities", len(detections) or 0))
        if cavities == 0:
            conclusion = "Không phát hiện sâu răng. Khuyến nghị duy trì chế độ chăm sóc răng miệng hiện tại."
        elif cavities < 3:
            conclusion = f"Phát hiện {cavities} vị trí nghi ngờ sâu răng. Nên theo dõi và điều trị sớm."
        else:
            conclusion = f"Phát hiện {cavities} vị trí sâu răng nghi ngờ. Khuyến nghị thăm khám chuyên khoa sớm."
        story.append(Paragraph(conclusion, styles["BodyTextVN"]))

        def draw_footer(canvas_obj, doc_obj):
            canvas_obj.saveState()
            canvas_obj.setFont(FONT_NAME, 8)
            canvas_obj.setFillColor(colors.HexColor("#666666"))
            canvas_obj.drawString(
                doc_obj.leftMargin,
                0.8 * cm,
                f"DentalCare Pro • {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
            )
            canvas_obj.restoreState()

        doc.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)
        pdf_bytes = buffer.getvalue()
        report_path.write_bytes(pdf_bytes)
        buffer.seek(0)

        logger.info("PDF report generated successfully at %s", report_path)
        return buffer, report_filename, report_path
