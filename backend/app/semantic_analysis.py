"""Local Ollama-powered semantic analysis for transcript content.

The model analyses transcript text only. It must not invent visual events,
speaker identities, game terminology, or facts not present in the transcript.
"""
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class SemanticAnalysisError(RuntimeError):
    """Raised when the local semantic model cannot return valid analysis."""


REQUIRED_FIELDS = (
    "hook",
    "interesting_moment",
    "payoff",
    "transcript_facts",
    "uncertain_information",
    "reasonable_interpretations",
    "clip_title",
    "confidence",
)


def analyse_transcript(
    transcript: dict[str, Any],
    base_url: str,
    model: str,
    timeout_seconds: int = 240,
) -> dict[str, Any]:
    """Ask Ollama for concise JSON analysis and validate its response."""
    transcript_text = str(transcript.get("text", "")).strip()
    if not transcript_text:
        transcript_text = " ".join(
            str(segment.get("text", "")).strip()
            for segment in transcript.get("segments", [])
            if isinstance(segment, dict)
        ).strip()
    if not transcript_text:
        raise ValueError("The saved transcript contains no text to analyse.")
    if len(transcript_text) > 20000:
        raise ValueError(
            "Transcript is too long for this initial local analysis endpoint "
            "(20,000 characters maximum)."
        )

    prompt = (
        "Analyse this transcript for a short-form video editor. Return one JSON "
        "object with exactly these fields: hook (string), interesting_moment "
        "(string), payoff (string), transcript_facts (array of strings), "
        "uncertain_information (array of strings), reasonable_interpretations "
        "(array of strings), clip_title (string), confidence (integer 0-100). "
        "Be concise. Use only transcript evidence. Do not invent names, events, "
        "game terms, visuals, or achievements. Flag unclear/mistranscribed words. "
        "Separate facts from interpretations. Confidence is interpretation "
        "confidence, not virality. If uncertain, say so.\n\n"
        f"TRANSCRIPT:\n{transcript_text}"
    )
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are ClipForge's cautious transcript analyst. "
                    "Return valid JSON only. Do not show reasoning."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "format": "json",
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "options": {
            "temperature": 0,
            "num_ctx": 1024,
            "num_predict": 256,
        },
    }
    request = Request(
        f"{base_url.rstrip('/')}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            api_result = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        raise SemanticAnalysisError(f"Ollama request failed: {exc}") from exc

    content = api_result.get("message", {}).get("content", "")
    try:
        result = json.loads(content)
    except (TypeError, json.JSONDecodeError) as exc:
        raise SemanticAnalysisError(
            "Ollama returned content that was not valid JSON."
        ) from exc

    if not isinstance(result, dict) or any(
        key not in result for key in REQUIRED_FIELDS
    ):
        raise SemanticAnalysisError(
            "Ollama response is missing one or more required fields."
        )
    for key in ("hook", "interesting_moment", "payoff", "clip_title"):
        if not isinstance(result[key], str):
            raise SemanticAnalysisError(f"Ollama returned an invalid value for {key}.")
    for key in (
        "transcript_facts",
        "uncertain_information",
        "reasonable_interpretations",
    ):
        if not isinstance(result[key], list) or not all(
            isinstance(item, str) for item in result[key]
        ):
            raise SemanticAnalysisError(f"Ollama returned an invalid list for {key}.")
    confidence = result["confidence"]
    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, int)
        or not 0 <= confidence <= 100
    ):
        raise SemanticAnalysisError(
            "Ollama confidence must be an integer from 0 to 100."
        )

    return {
        "engine": "ollama",
        "model": model,
        "status": "completed",
        "analysis": result,
        "limitations": [
            "Analysis is based on transcript text only; video visuals and audio tone are not inspected.",
            "Confidence measures interpretation confidence, not predicted virality.",
            "Claims in the transcript are not independently verified.",
        ],
    }
