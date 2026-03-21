import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm


def generate_pdf(data, original_img, result_img):

    font_path = os.path.join(os.path.dirname(__file__), "DejaVuSans.ttf")

    pdfmetrics.registerFont(
        TTFont("DejaVu", font_path)
    )

    file_path = "dental_report.pdf"

    c = canvas.Canvas(file_path, pagesize=A4)

    width, height = A4

    c.setFont("DejaVu", 18)
    c.drawString(170, height-50, "DentalCare Pro - Báo cáo phân tích")

    c.setFont("DejaVu", 12)

    y = height-100

    c.drawString(50, y, f"Tên: {data['name']}")
    y -= 20
    c.drawString(50, y, f"Ngày sinh: {data['birth_date']}")
    y -= 20
    c.drawString(50, y, f"Giới tính: {data['gender']}")
    y -= 20
    c.drawString(50, y, f"SĐT: {data['phone']}")
    y -= 20
    c.drawString(50, y, f"Địa chỉ: {data['address']}")

    y -= 40

    c.drawString(50, y, f"Số lượng sâu răng: {data['total_cavities']}")
    y -= 20
    c.drawString(50, y, f"Thời gian xử lý: {data['processing_time']} ms")

    y -= 40

    c.setFont("DejaVu", 14)
    c.drawString(50, y, "Ảnh X-ray")

    y -= 220

    c.drawImage(original_img, 50, y, width=8*cm, height=8*cm)
    c.drawImage(result_img, 300, y, width=8*cm, height=8*cm)

    y -= 60

    c.setFont("DejaVu", 14)
    c.drawString(50, y, "Khuyến cáo")

    c.setFont("DejaVu", 12)

    y -= 20
    c.drawString(60, y, "- Kiểm tra và điều trị sâu răng sớm")

    y -= 20
    c.drawString(60, y, "- Vệ sinh răng miệng sạch sẽ hàng ngày")

    y -= 20
    c.drawString(60, y, "- Hạn chế thực phẩm chứa nhiều đường")

    y -= 20
    c.drawString(60, y, "- Tái khám định kỳ 3-6 tháng")

    c.save()

    return file_path