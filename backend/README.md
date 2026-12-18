# ClipForge API

FastAPI service for local development.

## Requirements

- Python 3.11+
- FFmpeg installed and available on PATH
- OpenAI API key with API billing enabled
- pip

## Run locally on Windows

From the repository root:

```cmd
backend\.venv\Scripts\activate
pip install -r backend\requirements.txt
copy .env.example .env
```

Add your key to the root `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
```

Keep this key on the backend only. Never commit `.env` or expose the key in frontend code.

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

## OpenAI timestamp model note

OpenAI currently provides word-level timestamps through `whisper-1` with `verbose_json` and `timestamp_granularities=["word","segment"]`. OpenAI has announced that this legacy model is scheduled to shut down on February 26, 2027. The provider is isolated in `app/transcription.py` so it can be replaced before that date. Revalidate timestamp support and migration behavior before production launch.

OpenAI's transcription upload limit is 25 MB. ClipForge splits extracted mono 16 kHz WAV audio into ten-minute chunks, transcribes each, and offsets timestamps back to the original video timeline.

## Development limitations

This local development API does not yet implement authentication, per-user quotas, malware scanning, cloud object storage, or background job processing. Do not expose it publicly. Transcription currently runs inside the API request and can take time for long recordings.
