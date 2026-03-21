# Docker Quick Start

Repo nay da duoc bo sung Docker de nguoi khac clone ve va chay bang mot lenh.

## Yeu cau

- Docker Desktop

Khong can cai Python, virtual environment hay tu cai dependencies.

## Chay project

Tai thu muc goc cua repo, chay:

```bash
docker compose up --build
```

Sau do mo:

```text
http://localhost:5000
```

## Docker dang chay gi

Container se:

1. Build tu `python:3.10-slim`
2. Cai `torch` va `torchvision` ban CPU-only
3. Cai cac thu vien con lai trong `requirements.txt`
4. Copy source code hien tai cua repo vao image
5. Mo cong `5000`
6. Chay ung dung bang:

```bash
python app.py
```

Docker se chay theo code dang co trong repo GitHub tai thoi diem nguoi dung clone ve, khong chay theo ban tren Hugging Face.

## Vi sao ban Docker nay nhe hon

Docker da duoc toi uu theo huong an toan cho may khong co GPU:

- dung `torch` CPU-only thay vi keo ca cum `cuda` / `nvidia`
- dung `opencv-python-headless` thay vi `opencv-python`

Nho vay:

- lan build dau nhe hon
- it bi ket lau o buoc `exporting to image`
- phu hop hon cho may hoc tap va may khong co GPU

## Du lieu duoc giu lai

Docker duoc cau hinh de luu du lieu phat sinh ra ngoai container:

- `docker_data/backend_uploads`
- `docker_data/backend_reports`
- `docker_data/backend_storage`
- `docker_data/app_uploads`

Vi vay upload, lich su va bao cao van con sau khi restart container.

## Lenh huu ich

Chay nen:

```bash
docker compose up --build -d
```

Dung container:

```bash
docker compose down
```

Build lai sau khi sua code:

```bash
docker compose down
docker compose up --build
```

## File quan trong

- `Dockerfile`
- `docker-compose.yml`
- `.dockerignore`
- `README_DOCKER.md`
