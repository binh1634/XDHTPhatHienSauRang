# Docker Quick Start

Repo này đã được bổ sung bộ file Docker để người khác clone về và chạy bằng một lệnh.

## Yêu cầu

- Docker Desktop

Không cần cài Python, virtual environment hay tự cài dependencies.

## Chạy project

Tại thư mục gốc của repo, chạy:

```bash
docker compose up --build
```

Sau đó mở:

```text
http://localhost:5000
```

## Dữ liệu được giữ lại

Docker được cấu hình để lưu dữ liệu phát sinh ra ngoài container:

- `docker_data/backend_uploads`
- `docker_data/backend_reports`
- `docker_data/backend_storage`
- `docker_data/app_uploads`

Vì vậy upload, lịch sử và báo cáo vẫn còn sau khi restart container.

## Docker đang chạy gì

Container sẽ:

1. Build từ `python:3.10-slim`
2. Cài toàn bộ thư viện trong `requirements.txt`
3. Copy source code hiện tại của repo vào image
4. Mở cổng `5000`
5. Chạy ứng dụng bằng:

```bash
python app.py
```

Điều này có nghĩa là Docker sẽ chạy theo code đang có trong repo GitHub tại thời điểm người dùng clone về, không chạy theo bản trên Hugging Face.

## Lệnh hữu ích

Chạy nền:

```bash
docker compose up --build -d
```

Dừng container:

```bash
docker compose down
```

Build lại sau khi sửa code:

```bash
docker compose down
docker compose up --build
```

## File quan trọng

- `Dockerfile`
- `docker-compose.yml`
- `.dockerignore`
- `README_DOCKER.md`

## Gợi ý khi push GitHub

Nên commit các file sau:

```bash
git add Dockerfile docker-compose.yml .dockerignore .gitignore README_DOCKER.md
git commit -m "Add Docker setup for one-command local run"
git push origin main
```
