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


OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "hook": {"type": "string"},
        "interesting_moment": {"type": "string"},
        "payoff": {"type": "string"},
        "transcript_facts": {"type": "array", "items": {"type": "string"}},
        "uncertain_information": {"type": "array", "items": {"type": "string"}},
        "reasonable_interpretations": {"type": "array", "items": {"type": "string"}},
        "clip_title": {"type": "string"},
        "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
    },
    "required": [
        "hook",
        "interesting_moment",
        "payoff",
        "transcript_facts",
        "uncertain_information",
        "reasonable_interpretations",
        "clip_title",
        "confidence",
    ],
}


def analyse_transcript(
    transcript: dict[str, Any],
    base_url: str,
    model: str,
    timeout_seconds: int = 180,
) -> dict[str, Any]:
    """Ask Ollama to analyse a transcript and validate its structured response."""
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
        raise ValueError("Transcript is too long for this initial local analysis endpoint (20,000 characters maximum).")

    prompt = (
        "Analyse this video transcript for a short-form clip editor. "
        "Use only information explicitly supported by the transcript. "
        "Do not invent names, events, game terminology, visual actions, or achievements. "
        "Do not treat a speaker's claim as independently verified fact. "
        "Flag unclear or possibly mis-transcribed words in uncertain_information. "
        "Keep reasonable_interpretations clearly separate from transcript_facts. "
        "The hook, interesting_moment, and payoff must quote or faithfully describe the transcript. "
        "Write a concise, accurate clip_title. Confidence is confidence in the transcript-based "
        "interpretation, not a prediction of virality. Return every required field.\n\n"
        f"TRANSCRIPT:\n{transcript_text}"
    )
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are a cautious transcript analyst for ClipForge AI. Follow the user's evidence constraints exactly. /no_think",
            },
            {"role": "user", "content": prompt},
        ],
        "format": OUTPUT_SCHEMA,
        "stream": False,
        "options": {"temperature": 0, "num_ctx": 2048},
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
        raise SemanticAnalysisError("Ollama returned content that was not valid JSON.") from exc

    required = OUTPUT_SCHEMA["required"]
    if not isinstance(result, dict) or any(key not in result for key in required):
        raise SemanticAnalysisError("Ollama response is missing one or more required fields.")
    for key in (
        "hook",
        "interesting_moment",
        "payoff",
        "clip_title",
    ):
        if not isinstance(result[key], str):
            raise SemanticAnalysisError(f"Ollama returned an invalid value for {key}.")
    for key in (
        "transcript_facts",
        "uncertain_information",
        "reasonable_interpretations",
    ):
        if not isinstance(result[key], list) or not all(isinstance(item, str) for item in result[key]):
            raise SemanticAnalysisError(f"Ollama returned an invalid list for {key}.")
    confidence = result["confidence"]
    if isinstance(confidence, bool) or not isinstance(confidence, int) or not 0 <= confidence <= 100:
        raise SemanticAnalysisError("Ollama confidence must be an integer from 0 to 100.")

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
