# Docker Quick Start

This folder is a packageable snapshot based on the code currently running on Hugging Face Spaces.

## Goal

After cloning the repository, users only need one command:

```bash
docker compose up --build
```

Then open:

```text
http://localhost:5000
```

## Requirements

- Docker Desktop

No local Python installation, virtual environment, or manual dependency installation is required.

## Included files

- `Dockerfile`: builds the Flask + PyTorch application image
- `docker-compose.yml`: starts the app with one command
- `.dockerignore`: keeps the build context smaller

## How it works

The container:

- installs all Python dependencies
- copies the project code and model files
- starts the app with `python app.py`
- exposes the app on port `5000`

Generated data is stored outside the container in:

- `docker_data/uploads`
- `docker_data/reports`
- `docker_data/storage`

This means upload history and generated reports still exist after restarting the container.

## Run

From this folder:

```bash
docker compose up --build
```

To run in the background:

```bash
docker compose up --build -d
```

To stop:

```bash
docker compose down
```

## Notes

- First startup can take a while because Docker needs to build the image.
- The image includes the model files, so it will be fairly large.
- Local Docker runs without Hugging Face iframe restrictions.
