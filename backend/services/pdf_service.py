"""
HTML Report Generation Service
"""

from __future__ import annotations

import base64
import html
from datetime import datetime
from pathlib import Path

from backend.utils import REPORTS_FOLDER

import logging

logger = logging.getLogger(__name__)


class PDFReportService:
    """Generate printable HTML reports and store them in the reports folder."""

    @staticmethod
    def _safe(value, fallback="--") -> str:
        if value is None:
            return fallback
        text = str(value).strip()
        return text if text else fallback

    @staticmethod
    def _escape(value, fallback="--") -> str:
        return html.escape(PDFReportService._safe(value, fallback))

    @staticmethod
    def _image_src(value: str | None) -> str:
        if not value:
            return ""
        value = str(value).strip()
        if value.startswith("data:image"):
            return value
        path = Path(value)
        if path.exists():
            mime = "image/jpeg"
            suffix = path.suffix.lower()
            if suffix == ".png":
                mime = "image/png"
            elif suffix == ".bmp":
                mime = "image/bmp"
            encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
            return f"data:{mime};base64,{encoded}"
        return ""

    @staticmethod
    def _report_html(report_data: dict) -> str:
        patient_data = report_data.get("patient_data") or {}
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

        original_src = PDFReportService._image_src(report_data.get("original_image") or report_data.get("original_image_path"))
        result_src = PDFReportService._image_src(report_data.get("result_image") or report_data.get("result_image_path"))

        if detections:
            detection_items = "".join(
                f"""
                <tr>
                    <td>{index}</td>
                    <td>{html.escape(str(det.get('bbox', [])))}</td>
                    <td>{round((float(det.get('confidence', 0)) * 100) if float(det.get('confidence', 0)) <= 1 else float(det.get('confidence', 0)), 1)}%</td>
                </tr>
                """
                for index, det in enumerate(detections, start=1)
            )
        else:
            detection_items = """
                <tr>
                    <td colspan="3">Không phát hiện vùng sâu răng nghi ngờ.</td>
                </tr>
            """

        cavities = int(report_data.get("cavities", len(detections) or 0))
        if cavities == 0:
            conclusion = "Không phát hiện sâu răng. Khuyến nghị duy trì chế độ chăm sóc răng miệng hiện tại."
        elif cavities < 3:
            conclusion = f"Phát hiện {cavities} vị trí nghi ngờ sâu răng. Nên theo dõi và điều trị sớm."
        else:
            conclusion = f"Phát hiện {cavities} vị trí sâu răng nghi ngờ. Khuyến nghị thăm khám chuyên khoa sớm."

        return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Báo cáo phân tích sâu răng</title>
  <style>
    :root {{
      --ink: #18304b;
      --muted: #5c6b7a;
      --line: #d8e2ec;
      --panel: #f4f7fb;
      --accent: #1b8ef2;
      --paper: #ffffff;
    }}
    * {{
      box-sizing: border-box;
    }}
    body {{
      margin: 0;
      font-family: "Segoe UI", Tahoma, Arial, sans-serif;
      background: #eef3f8;
      color: var(--ink);
      line-height: 1.45;
    }}
    .toolbar {{
      position: sticky;
      top: 0;
      z-index: 10;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 14px 20px;
      background: rgba(255,255,255,0.95);
      border-bottom: 1px solid var(--line);
      backdrop-filter: blur(8px);
    }}
    .toolbar h1 {{
      margin: 0;
      font-size: 16px;
      font-weight: 700;
    }}
    .toolbar-actions {{
      display: flex;
      gap: 10px;
    }}
    .toolbar button {{
      border: none;
      background: var(--accent);
      color: white;
      padding: 10px 14px;
      border-radius: 10px;
      cursor: pointer;
      font-weight: 600;
    }}
    .page {{
      width: min(980px, calc(100% - 32px));
      margin: 24px auto 40px;
      background: var(--paper);
      border-radius: 24px;
      padding: 36px;
      box-shadow: 0 24px 70px rgba(20, 44, 78, 0.12);
    }}
    h2 {{
      margin: 0 0 8px;
      font-size: 34px;
      line-height: 1.15;
    }}
    .meta {{
      color: var(--muted);
      margin-bottom: 24px;
    }}
    .section {{
      margin-top: 28px;
    }}
    .section h3 {{
      margin: 0 0 14px;
      font-size: 22px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      border: 1px solid var(--line);
      overflow: hidden;
      border-radius: 18px;
    }}
    td, th {{
      border: 1px solid var(--line);
      padding: 12px 14px;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: var(--panel);
      font-weight: 700;
    }}
    td.label {{
      width: 30%;
      background: var(--panel);
      font-weight: 600;
    }}
    .image-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 18px;
    }}
    .image-card {{
      border: 1px solid var(--line);
      border-radius: 18px;
      overflow: hidden;
      background: #fff;
    }}
    .image-card h4 {{
      margin: 0;
      padding: 12px 14px;
      background: var(--panel);
      font-size: 16px;
    }}
    .image-card img {{
      display: block;
      width: 100%;
      max-height: 360px;
      object-fit: contain;
      background: #fff;
      padding: 12px;
    }}
    .list {{
      margin: 0;
      padding-left: 18px;
    }}
    .list li {{
      margin-bottom: 8px;
    }}
    @media print {{
      body {{
        background: white;
      }}
      .toolbar {{
        display: none;
      }}
      .page {{
        width: 100%;
        margin: 0;
        border-radius: 0;
        box-shadow: none;
        padding: 18px 10px;
      }}
    }}
    @media (max-width: 700px) {{
      .page {{
        padding: 20px;
      }}
      .image-grid {{
        grid-template-columns: 1fr;
      }}
      h2 {{
        font-size: 28px;
      }}
    }}
  </style>
</head>
<body>
  <div class="toolbar">
    <h1>Báo cáo phân tích sâu răng</h1>
    <div class="toolbar-actions">
      <button onclick="window.print()">In / Lưu PDF</button>
    </div>
  </div>

  <main class="page">
    <h2>BÁO CÁO PHÂN TÍCH SÂU RĂNG</h2>
    <div class="meta">Ngày tạo: {PDFReportService._escape(datetime.now().strftime('%d/%m/%Y %H:%M:%S'))}</div>

    <section class="section">
      <h3>Thông tin bệnh nhân</h3>
      <table>
        <tr><td class="label">Mã bệnh nhân</td><td>{PDFReportService._escape(report_data.get('patient_id'))}</td></tr>
        <tr><td class="label">Mã phân tích</td><td>{PDFReportService._escape(report_data.get('analysis_id'))}</td></tr>
        <tr><td class="label">Họ tên</td><td>{PDFReportService._escape(report_data.get('name') or patient_data.get('name'))}</td></tr>
        <tr><td class="label">Ngày sinh</td><td>{PDFReportService._escape(report_data.get('birth_date') or patient_data.get('birth_date'))}</td></tr>
        <tr><td class="label">Giới tính</td><td>{PDFReportService._escape(report_data.get('gender') or patient_data.get('gender'))}</td></tr>
        <tr><td class="label">Số điện thoại</td><td>{PDFReportService._escape(report_data.get('phone') or patient_data.get('phone'))}</td></tr>
        <tr><td class="label">Địa chỉ</td><td>{PDFReportService._escape(report_data.get('address') or patient_data.get('address'))}</td></tr>
        <tr><td class="label">Ngày khám</td><td>{PDFReportService._escape(report_data.get('exam_date'))}</td></tr>
      </table>
    </section>

    <section class="section">
      <h3>Hình ảnh</h3>
      <div class="image-grid">
        <article class="image-card">
          <h4>Ảnh gốc</h4>
          {"<img src='" + original_src + "' alt='Ảnh gốc'>" if original_src else "<div style='padding:14px;'>Không có ảnh</div>"}
        </article>
        <article class="image-card">
          <h4>Kết quả phân tích</h4>
          {"<img src='" + result_src + "' alt='Kết quả phân tích'>" if result_src else "<div style='padding:14px;'>Không có ảnh</div>"}
        </article>
      </div>
    </section>

    <section class="section">
      <h3>Thống kê</h3>
      <table>
        <tr><td class="label">Số sâu phát hiện</td><td>{PDFReportService._escape(report_data.get('cavities', len(detections)))}</td></tr>
        <tr><td class="label">Độ tin cậy trung bình</td><td>{PDFReportService._escape(str(confidence_avg) + '%')}</td></tr>
        <tr><td class="label">Thời gian xử lý</td><td>{PDFReportService._escape(report_data.get('processing_time'))} ms</td></tr>
      </table>
    </section>

    <section class="section">
      <h3>Chi tiết phát hiện</h3>
      <table>
        <thead>
          <tr>
            <th>STT</th>
            <th>Vị trí</th>
            <th>Độ tin cậy</th>
          </tr>
        </thead>
        <tbody>
          {detection_items}
        </tbody>
      </table>
    </section>

    <section class="section">
      <h3>Khuyến cáo</h3>
      <ul class="list">
        <li>Thực hiện kiểm tra và điều trị sớm nếu có triệu chứng nghi ngờ.</li>
        <li>Vệ sinh răng miệng sạch sẽ hằng ngày và dùng chỉ nha khoa đều đặn.</li>
        <li>Hạn chế thức ăn, đồ uống chứa nhiều đường.</li>
        <li>Tái khám định kỳ 3-6 tháng hoặc theo chỉ định của bác sĩ.</li>
      </ul>
    </section>

    <section class="section">
      <h3>Kết luận</h3>
      <p>{PDFReportService._escape(conclusion)}</p>
    </section>
  </main>
</body>
</html>"""

    @staticmethod
    def generate_report(report_data):
        """Generate printable HTML report and save it to disk."""
        REPORTS_FOLDER.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        analysis_id = PDFReportService._safe(report_data.get("analysis_id"), "report")
        report_filename = f"{analysis_id}_{timestamp}.html".replace("/", "_")
        report_path = REPORTS_FOLDER / report_filename

        html_content = PDFReportService._report_html(report_data)
        report_path.write_text(html_content, encoding="utf-8")

        logger.info("HTML report generated successfully at %s", report_path)
        return report_filename, report_path
