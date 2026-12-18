# ClipForge API

FastAPI service foundation for local development.

## Requirements

- Python 3.11+
- pip

## Run locally

From the repository root:

```bash
python -m venv backend/.venv
```

Windows PowerShell:

```powershell
.\backend\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --app-dir backend
```

macOS / Linux:

```bash
source backend/.venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --app-dir backend
```

API health check: http://localhost:8000/health  
Interactive API docs: http://localhost:8000/docs

## Upload endpoint

`POST /api/v1/videos/upload` using multipart form data with field name `file`.

Supported formats: MP4, MOV, WebM. The default maximum upload size is 2 GiB and can be changed with `CLIPFORGE_MAX_UPLOAD_BYTES`.

## Important security status

This is a development-only local storage endpoint. It does not yet implement user authentication, per-user quotas, malware scanning, cloud object storage, or background processing. Do not expose it publicly until those protections are implemented.
