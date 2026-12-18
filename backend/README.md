# ClipForge API

FastAPI service foundation for local development.

## Requirements

- Python 3.11+
- FFmpeg installed and available on PATH
- pip

## Run locally on Windows

From the repository root:

```cmd
backend\.venv\Scripts\activate
pip install -r backend\requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

API health check: http://localhost:8000/health  
Interactive API docs: http://localhost:8000/docs

## Upload and analyze a video

1. Upload using `POST /api/v1/videos/upload` with multipart form field `file`.
2. Use the returned `id` with `POST /api/v1/videos/{video_id}/analyze`.
3. The analyze endpoint reads duration, resolution, frame rate, and audio availability, then extracts mono 16 kHz WAV audio under `uploads/audio`.

Supported video formats: MP4, MOV, WebM. Default maximum upload size: 2 GiB.

## Development limitations

This local development endpoint does not yet implement user authentication, per-user quotas, malware scanning, cloud object storage, or background job processing. Do not expose it publicly. Audio extraction runs within the API request and is intended for initial local testing, not production-scale workloads.
