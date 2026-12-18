# ClipForge API

FastAPI service for local development.

## Requirements

- Python 3.10–3.12 recommended for the current faster-whisper dependency stack
- FFmpeg installed and available on PATH
- pip

The transcription engine is faster-whisper, an open-source implementation that runs locally. No OpenAI API key or per-minute transcription subscription is required. The first transcription downloads the selected model, so an internet connection and disk space are needed initially.

## Run locally on Windows

From the repository root:

```cmd
backend\\.venv\\Scripts\\activate
pip install -r backend\\requirements.txt
copy .env.example .env
```

Start the API:

```cmd
uvicorn app.main:app --reload --app-dir backend
```

API health check: http://localhost:8000/health  
Interactive API docs: http://localhost:8000/docs

## Video processing flow

1. Upload using `POST /api/v1/videos/upload` with multipart form field `file`.
2. Use the returned `id` with `POST /api/v1/videos/{video_id}/analyze`.
3. Call `POST /api/v1/videos/{video_id}/transcribe`.
4. Retrieve the saved result with `GET /api/v1/videos/{video_id}/transcript`.

The transcription response includes full text, word-level timestamps, segment timestamps, detected language, and provider/model metadata. Transcript JSON is stored under `uploads/transcripts`.

## Transcription configuration

Settings are read from the root `.env` file:

- `CLIPFORGE_TRANSCRIPTION_MODEL=base`: model size. `base` is a lighter starting point; `small` may improve accuracy but uses more memory and processing time.
- `CLIPFORGE_TRANSCRIPTION_DEVICE=cpu`: use CPU by default. Set to `cuda` only when a compatible NVIDIA CUDA environment is installed.
- `CLIPFORGE_TRANSCRIPTION_COMPUTE_TYPE=int8`: efficient CPU inference.

The model is downloaded automatically on first use and cached by the application process. Transcription runs on the computer hosting this API. The software is free, but cloud hosting, electricity, and internet data may still cost money.

## Development limitations

This local development API does not yet implement authentication, per-user quotas, malware scanning, cloud object storage, or background job processing. Do not expose it publicly. Transcription currently runs inside the API request and can take time for long recordings.
