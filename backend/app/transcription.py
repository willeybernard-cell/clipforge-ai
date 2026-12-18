import json
import subprocess
import tempfile
from pathlib import Path

from openai import APIError, OpenAI


class TranscriptionError(Exception):
    """Raised when audio cannot be transcribed or saved."""


CHUNK_SECONDS = 600
MAX_AUDIO_BYTES = 24 * 1024 * 1024
TRANSCRIPTION_MODEL = "whisper-1"


def _split_audio(audio_path: Path, work_dir: Path, ffmpeg_path: str) -> list[Path]:
    pattern = work_dir / "chunk_%03d.wav"
    command = [
        ffmpeg_path, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(audio_path), "-f", "segment",
        "-segment_time", str(CHUNK_SECONDS), "-reset_timestamps", "1",
        "-c:a", "pcm_s16le", str(pattern),
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=1800, check=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        raise TranscriptionError("FFmpeg could not split the audio into API-sized chunks.") from exc
    if result.returncode != 0:
        raise TranscriptionError("FFmpeg failed while preparing audio chunks.")

    chunks = sorted(work_dir.glob("chunk_*.wav"))
    if not chunks:
        raise TranscriptionError("No audio chunks were created.")
    if any(chunk.stat().st_size > MAX_AUDIO_BYTES for chunk in chunks):
        raise TranscriptionError("An audio chunk exceeds the safe 24 MB limit.")
    return chunks


def transcribe_audio(audio_path: Path, output_path: Path, api_key: str, ffmpeg_path: str = "ffmpeg") -> dict:
    """Transcribe audio with word timestamps and restore original timeline offsets."""
    if not audio_path.is_file():
        raise TranscriptionError("Extracted audio file was not found.")

    client = OpenAI(api_key=api_key, timeout=600.0, max_retries=2)
    all_words, all_segments, full_text = [], [], []
    detected_language = None

    try:
        with tempfile.TemporaryDirectory(prefix="clipforge-transcribe-") as temp:
            chunks = _split_audio(audio_path, Path(temp), ffmpeg_path)
            for index, chunk in enumerate(chunks):
                offset = index * CHUNK_SECONDS
                with chunk.open("rb") as audio_file:
                    result = client.audio.transcriptions.create(
                        model=TRANSCRIPTION_MODEL,
                        file=audio_file,
                        response_format="verbose_json",
                        timestamp_granularities=["word", "segment"],
                    )
                if detected_language is None:
                    detected_language = getattr(result, "language", None)
                if result.text:
                    full_text.append(result.text.strip())
                for word in getattr(result, "words", None) or []:
                    all_words.append({
                        "word": word.word,
                        "start": round(float(word.start) + offset, 3),
                        "end": round(float(word.end) + offset, 3),
                    })
                for segment in getattr(result, "segments", None) or []:
                    all_segments.append({
                        "id": len(all_segments),
                        "start": round(float(segment.start) + offset, 3),
                        "end": round(float(segment.end) + offset, 3),
                        "text": segment.text,
                    })
    except TranscriptionError:
        raise
    except APIError as exc:
        raise TranscriptionError(
            "OpenAI transcription failed. Check the API key, account billing, and API availability."
        ) from exc
    except Exception as exc:
        raise TranscriptionError("The transcription could not be completed.") from exc

    transcript = {
        "provider": "openai",
        "model": TRANSCRIPTION_MODEL,
        "language": detected_language,
        "text": " ".join(full_text).strip(),
        "words": all_words,
        "segments": all_segments,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        output_path.write_text(json.dumps(transcript, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as exc:
        raise TranscriptionError("The transcript could not be saved to local storage.") from exc
    return transcript
