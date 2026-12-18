from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings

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
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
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
    return {"status": "ok", "service": "clipforge-api", "version": "0.1.0"}


def valid_video_signature(extension: str, header: bytes) -> bool:
    if extension in {".mp4", ".mov"}:
        return len(header) >= 12 and header[4:8] == b"ftyp"
    if extension == ".webm":
        return header.startswith(bytes.fromhex("1A45DFA3"))
    return False


@app.post("/api/v1/videos/upload", status_code=201)
async def upload_video(file: UploadFile = File(...)):
    """Store a validated video in local development storage.

    Production uploads will move to signed cloud-storage uploads after
    authentication, quotas, malware scanning, and job orchestration are added.
    """
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()
    accepted_mimes = ALLOWED_TYPES.get(extension)

    if not accepted_mimes or file.content_type not in accepted_mimes:
        raise HTTPException(
            status_code=415,
            detail="Unsupported video. Upload an MP4, MOV, or WebM file.",
        )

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
                    raise HTTPException(
                        status_code=413,
                        detail="Video exceeds the configured upload size limit.",
                    )
                if first_chunk:
                    if not valid_video_signature(extension, chunk):
                        raise HTTPException(
                            status_code=415,
                            detail="The uploaded file does not appear to be a valid video.",
                        )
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
            "message": "Video received. Processing is not enabled yet.",
        }
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    finally:
        await file.close()
