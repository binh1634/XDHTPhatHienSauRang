---
title: Dental Cavity Detection AI
emoji: 🦷
colorFrom: blue
colorTo: green
sdk: docker
app_file: app.py
pinned: false
license: mit
---

# Dental Cavity Detection AI 🦷

Hệ thống phát hiện sâu răng tự động sử dụng trí tuệ nhân tạo với mô hình YOLO + UNet.

## Tính năng chính

- **Phát hiện tự động**: Sử dụng YOLOv8 để phát hiện vị trí nghi ngờ sâu răng
- **Phân đoạn chính xác**: UNet để xác định ranh giới sâu răng pixel-level
- **Giao diện web**: Giao diện thân thiện, responsive
- **Báo cáo PDF**: Tạo báo cáo chuyên nghiệp với hình ảnh và thống kê
- **Quản lý bệnh nhân**: Lưu trữ và tra cứu lịch sử phân tích

## Cách sử dụng

1. **Đăng nhập**: Sử dụng tài khoản mặc định hoặc tạo tài khoản mới
2. **Upload ảnh X-quang**: Chọn file ảnh X-quang răng miệng
3. **Nhập thông tin bệnh nhân**: Điền thông tin cá nhân
4. **Phân tích**: Hệ thống sẽ tự động phân tích và hiển thị kết quả
5. **Tải báo cáo**: Xuất báo cáo PDF chi tiết

## Công nghệ sử dụng

- **Backend**: Flask, Python
- **Frontend**: HTML, CSS, JavaScript
- **AI Models**: YOLOv8, UNet, PyTorch
- **Database**: SQLite (cho demo)

## Cài đặt và chạy local

```bash
# Clone repository
git clone https://github.com/binh1634/XDHTPhatHienSauRang-Yolo.git
cd XDHTPhatHienSauRang-Yolo

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py
```

## API Endpoints

- `GET /` - Trang chủ
- `POST /api/auth/login` - Đăng nhập
- `POST /api/predict` - Phân tích ảnh
- `POST /api/generate_report` - Tạo báo cáo PDF

## Thông tin liên hệ

- **Tác giả**: KhanhBinh
- **Email**: [your-email@example.com]
- **GitHub**: [https://github.com/binh1634/XDHTPhatHienSauRang-Yolo]

## License

MIT License - Xem file LICENSE để biết thêm chi tiết.
python app.py
```

## API Endpoints

- `GET /` - Trang chủ
- `POST /api/auth/login` - Đăng nhập
- `POST /api/predict` - Phân tích ảnh
- `POST /api/generate_report` - Tạo báo cáo PDF

## Thông tin liên hệ

- **Tác giả**: KhanhBinh
- **Email**: [your-email@example.com]
- **GitHub**: [https://github.com/binh1634/XDHTPhatHienSauRang-Yolo]

## License

MIT License - Xem file LICENSE để biết thêm chi tiết.
=======
title: Dental Cavity Detection
emoji: 📉
colorFrom: green
colorTo: indigo
sdk: docker
pinned: false
---

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference
>>>>>>> 4e8b973ffb93b69237e4742852d485d33a80c50d
