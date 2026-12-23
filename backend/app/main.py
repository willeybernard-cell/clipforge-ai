from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID, uuid4
import json
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .media import analyze_video, extract_audio, MediaProcessingError
from .transcription import transcribe_audio, TranscriptionError
from .moment_detection import detect_moments
from .semantic_analysis import analyse_transcript, SemanticAnalysisError

settings = get_settings()
ALLOWED_TYPES = {
    ".mp4": {"video/mp4"},
    ".mov": {"video/quicktime", "video/mov"},
    ".webm": {"video/webm"},
}
CHUNK_SIZE = 1024 * 1024


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    (settings.storage_dir / "audio").mkdir(parents=True, exist_ok=True)
    (settings.storage_dir / "transcripts").mkdir(parents=True, exist_ok=True)
    (settings.storage_dir / "moments").mkdir(parents=True, exist_ok=True)
    (settings.storage_dir / "semantic_analysis").mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.4.0",
    description="API foundation for the ClipForge AI video platform.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "clipforge-api", "version": "0.4.0"}


def valid_video_signature(extension: str, header: bytes) -> bool:
    if extension in {".mp4", ".mov"}:
        return len(header) >= 12 and header[4:8] == b"ftyp"
    if extension == ".webm":
        return header.startswith(bytes.fromhex("1A45DFA3"))
    return False


def find_video(video_id: str) -> Path:
    try:
        normalized_id = str(UUID(video_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid video ID.") from exc
    matches = [
        path for path in settings.storage_dir.glob(f"{normalized_id}.*")
        if path.is_file() and path.suffix.lower() in ALLOWED_TYPES
    ]
    if not matches:
        raise HTTPException(status_code=404, detail="Uploaded video was not found.")
    return matches[0]


@app.post("/api/v1/videos/upload", status_code=201)
async def upload_video(file: UploadFile = File(...)):
    """Store a validated video in local development storage."""
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()
    accepted_mimes = ALLOWED_TYPES.get(extension)
    if not accepted_mimes or file.content_type not in accepted_mimes:
        raise HTTPException(status_code=415, detail="Unsupported video. Upload an MP4, MOV, or WebM file.")

    video_id = str(uuid4())
    temp_path = settings.storage_dir / f".{video_id}.part"
    final_path = settings.storage_dir / f"{video_id}{extension}"
    total_bytes = 0
    first_chunk = True
    try:
        with temp_path.open("wb") as destination:
            while chunk := await file.read(CHUNK_SIZE):
                total_bytes += len(chunk)
                if total_bytes > settings.max_upload_bytes:
                    raise HTTPException(status_code=413, detail="Video exceeds the configured upload size limit.")
                if first_chunk:
                    if not valid_video_signature(extension, chunk):
                        raise HTTPException(status_code=415, detail="The uploaded file does not appear to be a valid video.")
                    first_chunk = False
                destination.write(chunk)
        if total_bytes == 0:
            raise HTTPException(status_code=400, detail="The uploaded file is empty.")
        os.replace(temp_path, final_path)
        return {
            "id": video_id,
            "filename": filename,
            "size_bytes": total_bytes,
            "status": "uploaded",
            "message": "Video received. You can now request media analysis.",
        }
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    finally:
        await file.close()


@app.post("/api/v1/videos/{video_id}/analyze")
async def analyze_uploaded_video(video_id: str):
    """Inspect an uploaded video and extract mono 16 kHz WAV audio for transcription."""
    video_path = find_video(video_id)
    audio_path = settings.storage_dir / "audio" / f"{video_id}.wav"
    try:
        metadata = analyze_video(video_path, settings.ffmpeg_path)
        if not metadata["has_audio"]:
            raise HTTPException(status_code=422, detail="This video has no audio track to transcribe.")
        extract_audio(video_path, audio_path, settings.ffmpeg_path)
    except MediaProcessingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "video_id": video_id,
        "status": "audio_extracted",
        "video": metadata,
        "audio": {
            "format": "wav",
            "sample_rate_hz": 16000,
            "channels": 1,
            "ready_for_transcription": True,
            "storage_name": audio_path.name,
        },
        "message": "Audio extraction completed. Request transcription to generate word-level timestamps.",
    }


@app.post("/api/v1/videos/{video_id}/transcribe")
def transcribe_uploaded_video(video_id: str):
    """Transcribe extracted audio and persist word/segment timestamps."""
    audio_path = settings.storage_dir / "audio" / f"{video_id}.wav"
    if not audio_path.is_file():
        raise HTTPException(status_code=409, detail="Audio has not been extracted. Run the analyze endpoint first.")
    transcript_path = settings.storage_dir / "transcripts" / f"{video_id}.json"
    try:
        transcript = transcribe_audio(
            audio_path,
            transcript_path,
            settings.transcription_model,
            settings.transcription_device,
            settings.transcription_compute_type,
        )
    except TranscriptionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {
        "video_id": video_id,
        "status": "transcribed",
        "provider": transcript["provider"],
        "model": transcript["model"],
        "language": transcript.get("language"),
        "text": transcript["text"],
        "word_count": len(transcript["words"]),
        "words": transcript["words"],
        "segments": transcript["segments"],
        "transcript_storage_name": transcript_path.name,
        "message": "Transcription completed with word-level timestamps.",
    }


@app.get("/api/v1/videos/{video_id}/transcript")
def get_video_transcript(video_id: str):
    """Return a previously saved transcript."""
    try:
        normalized_id = str(UUID(video_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid video ID.") from exc
    transcript_path = settings.storage_dir / "transcripts" / f"{normalized_id}.json"
    if not transcript_path.is_file():
        raise HTTPException(status_code=404, detail="Transcript was not found.")
    return json.loads(transcript_path.read_text(encoding="utf-8"))



@app.post("/api/v1/videos/{video_id}/semantic-analysis")
def analyse_video_transcript(video_id: str):
    """Analyse a saved transcript with the locally running Ollama model."""
    try:
        normalized_id = str(UUID(video_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid video ID.") from exc

    transcript_path = settings.storage_dir / "transcripts" / f"{normalized_id}.json"
    if not transcript_path.is_file():
        raise HTTPException(
            status_code=409,
            detail="Transcript was not found. Run transcription before semantic analysis.",
        )

    try:
        transcript = json.loads(transcript_path.read_text(encoding="utf-8"))
        result = analyse_transcript(
            transcript,
            settings.ollama_base_url,
            settings.ollama_model,
            settings.ollama_timeout_seconds,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except SemanticAnalysisError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    result["video_id"] = normalized_id
    result_path = settings.storage_dir / "semantic_analysis" / f"{normalized_id}.json"
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    result["storage_name"] = result_path.name
    return result


@app.get("/api/v1/videos/{video_id}/semantic-analysis")
def get_video_semantic_analysis(video_id: str):
    """Return the most recently saved semantic analysis for a video."""
    try:
        normalized_id = str(UUID(video_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid video ID.") from exc

    result_path = settings.storage_dir / "semantic_analysis" / f"{normalized_id}.json"
    if not result_path.is_file():
        raise HTTPException(status_code=404, detail="Semantic analysis was not found.")
    return json.loads(result_path.read_text(encoding="utf-8"))



@app.post("/api/v1/videos/{video_id}/detect-moments")
def detect_video_moments(video_id: str):
    """Rank candidate clip windows from a previously saved transcript."""
    try:
        normalized_id = str(UUID(video_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid video ID.") from exc

    transcript_path = settings.storage_dir / "transcripts" / f"{normalized_id}.json"
    if not transcript_path.is_file():
        raise HTTPException(
            status_code=409,
            detail="Transcript was not found. Run transcription before detecting moments.",
        )

    try:
        transcript = json.loads(transcript_path.read_text(encoding="utf-8"))
        result = detect_moments(transcript, min_duration=60, max_duration=90)
    except (ValueError, TypeError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"Moment detection failed: {exc}") from exc

    result["video_id"] = normalized_id
    moments_path = settings.storage_dir / "moments" / f"{normalized_id}.json"
    moments_path.parent.mkdir(parents=True, exist_ok=True)
    moments_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    result["moments_storage_name"] = moments_path.name
    return result


@app.get("/api/v1/videos/{video_id}/moments")
def get_video_moments(video_id: str):
    """Return previously detected candidate moments."""
    try:
        normalized_id = str(UUID(video_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid video ID.") from exc

    moments_path = settings.storage_dir / "moments" / f"{normalized_id}.json"
    if not moments_path.is_file():
        raise HTTPException(status_code=404, detail="Detected moments were not found.")
    return json.loads(moments_path.read_text(encoding="utf-8"))
