import re
import subprocess
from pathlib import Path


class MediaProcessingError(Exception):
    """Raised when FFmpeg cannot inspect or convert a media file."""


def _run(command: list[str], timeout: int = 1800) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise MediaProcessingError(
            "FFmpeg was not found. Install FFmpeg and make sure it is available on PATH."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise MediaProcessingError("Media processing timed out.") from exc


def analyze_video(video_path: Path, ffmpeg_path: str = "ffmpeg") -> dict:
    result = _run([
        ffmpeg_path,
        "-hide_banner",
        "-i",
        str(video_path),
        "-f",
        "null",
        "-",
    ])

    output = result.stderr or ""
    if result.returncode != 0:
        raise MediaProcessingError("FFmpeg could not read this video. Check that the file is valid.")

    duration_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", output)
    video_match = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", output, re.DOTALL)
    fps_match = re.search(r"(\d+(?:\.\d+)?)\s*fps", output)
    audio_match = re.search(r"Audio:", output)

    if not duration_match or not video_match:
        raise MediaProcessingError("Could not read the video's duration or resolution.")

    hours, minutes, seconds = duration_match.groups()
    duration_seconds = int(hours) * 3600 + int(minutes) * 60 + float(seconds)

    return {
        "duration_seconds": round(duration_seconds, 3),
        "width": int(video_match.group(1)),
        "height": int(video_match.group(2)),
        "frame_rate": float(fps_match.group(1)) if fps_match else None,
        "has_audio": bool(audio_match),
    }


def extract_audio(video_path: Path, audio_path: Path, ffmpeg_path: str = "ffmpeg") -> None:
    audio_path.parent.mkdir(parents=True, exist_ok=True)
    result = _run([
        ffmpeg_path,
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(audio_path),
    ])

    if result.returncode != 0 or not audio_path.exists() or audio_path.stat().st_size == 0:
        audio_path.unlink(missing_ok=True)
        raise MediaProcessingError("FFmpeg could not extract audio from this video.")
