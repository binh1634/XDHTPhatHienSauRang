"""
PDF Report Generation Service
"""

from __future__ import annotations

import base64
import unicodedata
from datetime import datetime
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

from backend.utils import PROJECT_ROOT, REPORTS_FOLDER

import logging

logger = logging.getLogger(__name__)

PAGE_WIDTH = 1240
PAGE_HEIGHT = 1754
MARGIN_X = 72
MARGIN_Y = 72
LINE_COLOR = (216, 226, 236)
LABEL_BG = (244, 247, 251)
TEXT_COLOR = (24, 39, 75)
SUBTEXT_COLOR = (90, 103, 117)

FONT_PATH_REGULAR = None
FONT_PATH_BOLD = None
for regular_path, bold_path in [
    (
        PROJECT_ROOT / "backend" / "fonts" / "Tahoma.ttf",
        PROJECT_ROOT / "backend" / "fonts" / "Tahoma-Bold.ttf",
    ),
    (
        PROJECT_ROOT / "app" / "arial.ttf",
        PROJECT_ROOT / "app" / "arial.ttf",
    ),
    (
        PROJECT_ROOT / "backend" / "fonts" / "DejaVuSans.ttf",
        PROJECT_ROOT / "backend" / "fonts" / "DejaVuSans.ttf",
    ),
]:
    if regular_path.exists():
        FONT_PATH_REGULAR = regular_path
        FONT_PATH_BOLD = bold_path if bold_path.exists() else regular_path
        break


class PDFReportService:
    """Service for generating PDF reports with Pillow."""

    @staticmethod
    def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        selected_path = FONT_PATH_BOLD if bold and FONT_PATH_BOLD is not None else FONT_PATH_REGULAR
        if selected_path is not None:
            return ImageFont.truetype(str(selected_path), size=size)
        return ImageFont.load_default()

    @staticmethod
    def _safe(value, fallback="--") -> str:
        if value is None:
            return fallback
        text = str(value).strip()
        if not text:
            return fallback
        normalized = unicodedata.normalize("NFD", text)
        ascii_text = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
        replacements = {"đ": "d", "Đ": "D"}
        return "".join(replacements.get(ch, ch) for ch in ascii_text)

    @staticmethod
    def _decode_image(image_value: str | None) -> Image.Image | None:
        if not image_value:
            return None
        try:
            if image_value.startswith("data:image"):
                _, encoded = image_value.split(",", 1)
                return Image.open(BytesIO(base64.b64decode(encoded))).convert("RGB")

            path = Path(image_value)
            if path.exists():
                return Image.open(path).convert("RGB")
        except (ValueError, UnidentifiedImageError) as exc:
            logger.warning("Could not decode image for PDF: %s", exc)
        return None

    @staticmethod
    def _draw_multiline(draw: ImageDraw.ImageDraw, text: str, xy, font, fill, max_width, line_gap=8):
        x, y = xy
        lines = []
        current = ""
        for word in text.split():
            candidate = f"{current} {word}".strip()
            if draw.textlength(candidate, font=font) <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        if not lines:
            lines = [text]

        for line in lines:
            draw.text((x, y), line, font=font, fill=fill)
            bbox = draw.textbbox((x, y), line, font=font)
            y = bbox[3] + line_gap
        return y

    @staticmethod
    def _draw_section_title(draw, text, x, y):
        font = PDFReportService._font(28, bold=True)
        draw.text((x, y), text, font=font, fill=TEXT_COLOR)
        bbox = draw.textbbox((x, y), text, font=font)
        return bbox[3] + 18

    @staticmethod
    def _draw_table(draw, x, y, rows, label_width=250, value_width=520, row_height=42):
        label_font = PDFReportService._font(18, bold=True)
        value_font = PDFReportService._font(18)
        table_width = label_width + value_width

        for index, (label, value) in enumerate(rows):
            top = y + index * row_height
            bottom = top + row_height
            draw.rectangle((x, top, x + label_width, bottom), fill=LABEL_BG, outline=LINE_COLOR, width=1)
            draw.rectangle((x + label_width, top, x + table_width, bottom), fill=(255, 255, 255), outline=LINE_COLOR, width=1)
            draw.text((x + 10, top + 9), label, font=label_font, fill=TEXT_COLOR)
            draw.text((x + label_width + 10, top + 9), value, font=value_font, fill=(0, 0, 0))

        return y + len(rows) * row_height

    @staticmethod
    def _draw_image_panel(page, draw, title, image, x, y, width=510, height=320):
        title_font = PDFReportService._font(18, bold=True)
        draw.rectangle((x, y, x + width, y + 40), fill=LABEL_BG, outline=LINE_COLOR, width=1)
        draw.text((x + 10, y + 8), title, font=title_font, fill=TEXT_COLOR)
        draw.rectangle((x, y + 40, x + width, y + height), fill=(255, 255, 255), outline=LINE_COLOR, width=1)

        if image is None:
            body_font = PDFReportService._font(18)
            draw.text((x + 10, y + 60), "Khong co anh", font=body_font, fill=SUBTEXT_COLOR)
            return

        inner_width = width - 24
        inner_height = height - 64
        resized = image.copy()
        resized.thumbnail((inner_width, inner_height))
        paste_x = x + 12 + (inner_width - resized.width) // 2
        paste_y = y + 52 + (inner_height - resized.height) // 2
        page.paste(resized, (paste_x, paste_y))

    @staticmethod
    def generate_report(report_data):
        """Generate a report, save it to disk, and return the in-memory buffer."""
        REPORTS_FOLDER.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        analysis_id = PDFReportService._safe(report_data.get("analysis_id"), "report")
        report_filename = f"{analysis_id}_{timestamp}.pdf".replace("/", "_")
        report_path = REPORTS_FOLDER / report_filename

        page = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
        draw = ImageDraw.Draw(page)

        title_font = PDFReportService._font(44, bold=True)
        subtitle_font = PDFReportService._font(18)
        body_font = PDFReportService._font(19)

        y = MARGIN_Y
        draw.text((MARGIN_X, y), "BAO CAO PHAN TICH SAU RANG", font=title_font, fill=(0, 0, 0))
        y += 64
        draw.text((MARGIN_X, y), f"Ngay tao: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", font=subtitle_font, fill=SUBTEXT_COLOR)
        y += 70

        y = PDFReportService._draw_section_title(draw, "Thong Tin Benh Nhan", MARGIN_X, y)

        patient_data = report_data.get("patient_data") or {}
        patient_rows = [
            ("Ma benh nhan", PDFReportService._safe(report_data.get("patient_id"))),
            ("Ma phan tich", PDFReportService._safe(report_data.get("analysis_id"))),
            ("Ho ten", PDFReportService._safe(report_data.get("name") or patient_data.get("name"))),
            ("Ngay sinh", PDFReportService._safe(report_data.get("birth_date") or patient_data.get("birth_date"))),
            ("Gioi tinh", PDFReportService._safe(report_data.get("gender") or patient_data.get("gender"))),
            ("So dien thoai", PDFReportService._safe(report_data.get("phone") or patient_data.get("phone"))),
            ("Dia chi", PDFReportService._safe(report_data.get("address") or patient_data.get("address"))),
            ("Ngay kham", PDFReportService._safe(report_data.get("exam_date"))),
        ]
        y = PDFReportService._draw_table(draw, MARGIN_X, y, patient_rows)
        y += 34

        y = PDFReportService._draw_section_title(draw, "Hinh Anh", MARGIN_X, y)
        original_image = PDFReportService._decode_image(report_data.get("original_image") or report_data.get("original_image_path"))
        result_image = PDFReportService._decode_image(report_data.get("result_image") or report_data.get("result_image_path"))
        PDFReportService._draw_image_panel(page, draw, "Anh goc", original_image, MARGIN_X, y)
        PDFReportService._draw_image_panel(page, draw, "Ket qua phan tich", result_image, MARGIN_X + 540, y)
        y += 350

        y = PDFReportService._draw_section_title(draw, "Thong Ke", MARGIN_X, y)
        detections = report_data.get("detections") or []
        confidence_avg = report_data.get("confidence_avg")
        if confidence_avg in (None, "", "--"):
            if detections:
                confidence_avg = round(
                    sum((float(det.get("confidence", 0)) * 100) if float(det.get("confidence", 0)) <= 1 else float(det.get("confidence", 0)) for det in detections) / len(detections),
                    1
                )
            else:
                confidence_avg = 0
        stats_rows = [
            ("So sau phat hien", str(report_data.get("cavities", len(detections)))),
            ("Do tin cay trung binh", f"{confidence_avg}%"),
            ("Thoi gian xu ly", f"{PDFReportService._safe(report_data.get('processing_time'))} ms"),
        ]
        y = PDFReportService._draw_table(draw, MARGIN_X, y, stats_rows, label_width=320, value_width=250)
        y += 30

        y = PDFReportService._draw_section_title(draw, "Chi Tiet Phat Hien", MARGIN_X, y)
        if detections:
            for index, det in enumerate(detections, start=1):
                bbox = det.get("bbox", [])
                bbox_text = f"Sau #{index}: Vi tri {bbox}"
                confidence = float(det.get("confidence", 0))
                if confidence <= 1:
                    confidence *= 100
                line = f"{bbox_text} | Do tin cay: {round(confidence, 1)}%"
                draw.text((MARGIN_X, y), line, font=body_font, fill=(0, 0, 0))
                y += 28
        else:
            draw.text((MARGIN_X, y), "Khong phat hien vung sau rang nghi ngo.", font=body_font, fill=SUBTEXT_COLOR)
            y += 28

        y += 16
        y = PDFReportService._draw_section_title(draw, "Khuyen Cao", MARGIN_X, y)
        recommendations = [
            "- Thuc hien kiem tra va dieu tri som neu co trieu chung nghi ngo.",
            "- Ve sinh rang mieng sach se hang ngay va dung chi nha khoa deu dan.",
            "- Han che do an, do uong chua nhieu duong.",
            "- Tai kham dinh ky 3-6 thang hoac theo chi dinh cua bac si.",
        ]
        for recommendation in recommendations:
            draw.text((MARGIN_X, y), recommendation, font=body_font, fill=(0, 0, 0))
            y += 30

        y += 12
        y = PDFReportService._draw_section_title(draw, "Ket Luan", MARGIN_X, y)
        cavities = int(report_data.get("cavities", len(detections) or 0))
        if cavities == 0:
            conclusion = "Khong phat hien sau rang. Khuyen nghi duy tri che do cham soc rang mieng hien tai."
        elif cavities < 3:
            conclusion = f"Phat hien {cavities} vi tri nghi ngo sau rang. Nen theo doi va dieu tri som."
        else:
            conclusion = f"Phat hien {cavities} vi tri sau rang nghi ngo. Khuyen nghi tham kham chuyen khoa som."
        y = PDFReportService._draw_multiline(draw, conclusion, (MARGIN_X, y), body_font, (0, 0, 0), PAGE_WIDTH - 2 * MARGIN_X)

        footer_font = PDFReportService._font(14)
        draw.text((MARGIN_X, PAGE_HEIGHT - 42), f"DentalCare Pro - {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", font=footer_font, fill=SUBTEXT_COLOR)

        buffer = BytesIO()
        page.save(buffer, format="PDF", resolution=150.0)
        pdf_bytes = buffer.getvalue()
        report_path.write_bytes(pdf_bytes)
        buffer.seek(0)

        logger.info("PDF report generated successfully at %s", report_path)
        return buffer, report_filename, report_path
