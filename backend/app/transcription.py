
import json
import logging
from functools import lru_cache
from pathlib import Path

from faster_whisper import WhisperModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranscriptionError(Exception):
    """Raised when audio cannot be transcribed or saved."""


@lru_cache(maxsize=2)
def get_transcription_model(
    model_size: str,
    device: str,
    compute_type: str
) -> WhisperModel:
    """Load each configured model once."""
    try:
        return WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
        )
    except Exception as exc:
        logger.exception("Whisper model loading failed")
        raise TranscriptionError(
            f"Model loading failed: {type(exc).__name__}: {exc}"
        ) from exc


def transcribe_audio(
    audio_path: Path,
    output_path: Path,
    model_size: str = "base",
    device: str = "cpu",
    compute_type: str = "int8",
) -> dict:
    """Run local Whisper transcription and save timestamps."""

    if not audio_path.is_file():
        raise TranscriptionError("Extracted audio file was not found.")

    model = get_transcription_model(model_size, device, compute_type)

    try:
        segments_generator, info = model.transcribe(
            str(audio_path),
            word_timestamps=True,
            vad_filter=True,
            condition_on_previous_text=False,
        )

        words = []
        segments = []
        full_text = []

        for segment in segments_generator:
            segment_text = (segment.text or "").strip()

            if segment_text:
                full_text.append(segment_text)

            segments.append({
                "id": len(segments),
                "start": round(float(segment.start), 3),
                "end": round(float(segment.end), 3),
                "text": segment_text,
            })

            for word in segment.words or []:
                words.append({
                    "word": word.word,
                    "start": round(float(word.start), 3),
                    "end": round(float(word.end), 3),
                    "probability": round(float(word.probability), 4),
                })

    except Exception as exc:
        logger.exception("Whisper transcription failed")
        raise TranscriptionError(
            f"Transcription failed: {type(exc).__name__}: {exc}"
        ) from exc

    transcript = {
        "provider": "faster-whisper",
        "model": model_size,
        "language": getattr(info, "language", None),
        "language_probability": getattr(info, "language_probability", None),
        "text": " ".join(full_text).strip(),
        "words": words,
        "segments": segments,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        output_path.write_text(
            json.dumps(transcript, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as exc:
        raise TranscriptionError(
            "The transcript could not be saved to local storage."
        ) from exc

    return transcript
