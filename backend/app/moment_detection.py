"""Transcript-based candidate moment detection.

This first version is a deterministic, explainable heuristic. It does not claim
to understand video visuals or replace a semantic language model.
"""
import re
from typing import Any

HOOK_PATTERNS = (
    r"\b(?:wait|what|why|how|who|when|where|is that|are you|did you|do you)\b",
    r"\b(?:you won't believe|the truth is|here is why|listen|look)\b",
)
REACTION_PATTERNS = (
    r"\b(?:wow|whoa|no way|oh my|let's go|gg|bro|insane|crazy|unbelievable)\b",
    r"\b(?:laugh|laughter|laughing|screaming|shocked|surprised|react)\b",
)
PAYOFF_PATTERNS = (
    r"\b(?:because|that's why|which means|the reason|so that|in the end)\b",
    r"\b(?:best|worst|most|first|never|always|finally|actually)\b",
)


def _matches(text: str, patterns: tuple[str, ...]) -> int:
    return sum(len(re.findall(pattern, text, flags=re.IGNORECASE)) for pattern in patterns)


def _score_candidate(text: str, duration: float, segment_count: int) -> dict[str, Any]:
    normalized = text.strip()
    words = re.findall(r"\b[\w']+\b", normalized)
    hook_hits = _matches(normalized, HOOK_PATTERNS)
    reaction_hits = _matches(normalized, REACTION_PATTERNS)
    payoff_hits = _matches(normalized, PAYOFF_PATTERNS)

    hook = min(100, 35 + hook_hits * 22)
    engagement = min(100, 30 + reaction_hits * 24 + normalized.count("!") * 8 + normalized.count("?") * 5)
    clarity = 75 if len(words) >= 12 else min(75, len(words) * 6)
    completeness = 85 if normalized.endswith((".", "!", "?")) else 55
    standalone = min(100, 35 + payoff_hits * 18 + (15 if len(words) >= 18 else 0))
    if segment_count >= 2:
        standalone = min(100, standalone + 5)

    overall = round(
        hook * 0.20
        + engagement * 0.25
        + clarity * 0.20
        + completeness * 0.15
        + standalone * 0.20
    )
    reasons = []
    if hook_hits:
        reasons.append("Contains a question or hook-style opening.")
    if reaction_hits:
        reasons.append("Contains reaction or high-energy language.")
    if payoff_hits:
        reasons.append("Contains language that may provide a payoff or explanation.")
    if completeness >= 80:
        reasons.append("Ends with sentence punctuation.")
    if not reasons:
        reasons.append("Selected as a transcript window; no strong lexical signal was detected.")

    return {
        "score": overall,
        "score_breakdown": {
            "hook": round(hook),
            "engagement": round(engagement),
            "clarity": round(clarity),
            "completeness": round(completeness),
            "standalone_context": round(standalone),
        },
        "reasons": reasons,
    }


def detect_moments(
    transcript: dict[str, Any],
    min_duration: float = 60.0,
    max_duration: float = 90.0,
    max_candidates: int = 10,
) -> dict[str, Any]:
    """Generate ranked clip windows from transcript segments and word timestamps."""
    segments = [
        item for item in transcript.get("segments", [])
        if isinstance(item, dict) and item.get("text", "").strip()
    ]
    words = transcript.get("words", [])
    if not segments:
        raise ValueError("The transcript contains no usable speech segments.")

    source_start = min(float(item["start"]) for item in segments)
    source_end = max(float(item["end"]) for item in segments)
    source_duration = max(0.0, source_end - source_start)
    candidates = []

    # For each segment start, take the earliest complete-sentence window
    # that reaches the requested minimum while staying within the maximum.
    for start_index in range(len(segments)):
        for end_index in range(start_index, len(segments)):
            start = float(segments[start_index]["start"])
            end = float(segments[end_index]["end"])
            duration = end - start
            if duration > max_duration:
                break
            if duration >= min_duration:
                candidates.append((start_index, end_index, start, end))
                break

    short_source = source_duration < min_duration
    if not candidates and short_source:
        candidates = [(0, len(segments) - 1, source_start, source_end)]

    results = []
    seen = set()
    for start_index, end_index, start, end in candidates:
        # Prefer word-level boundaries where timestamps are available.
        selected_words = [
            item for item in words
            if float(item.get("start", -1)) >= start - 0.05
            and float(item.get("end", 0)) <= end + 0.05
        ]
        if selected_words:
            start = float(selected_words[0]["start"])
            end = float(selected_words[-1]["end"])

        text = " ".join(
            str(item.get("text", "")).strip()
            for item in segments[start_index:end_index + 1]
        ).strip()
        key = (round(start, 2), round(end, 2))
        if not text or key in seen:
            continue
        seen.add(key)

        scoring = _score_candidate(text, end - start, end_index - start_index + 1)
        results.append({
            "id": f"moment_{len(results) + 1}",
            "start": round(start, 3),
            "end": round(end, 3),
            "duration_seconds": round(end - start, 3),
            "text": text,
            **scoring,
            "within_preferred_duration": min_duration <= (end - start) <= max_duration,
        })

    results.sort(key=lambda item: item["score"], reverse=True)
    results = results[:max_candidates]
    for index, item in enumerate(results, start=1):
        item["rank"] = index
        item["id"] = f"moment_{index}"

    return {
        "engine": "transcript-heuristics",
        "engine_version": "0.1.0",
        "status": "completed",
        "source_duration_seconds": round(source_duration, 3),
        "preferred_duration_seconds": {
            "min": min_duration,
            "max": max_duration,
        },
        "source_shorter_than_preference": short_source,
        "candidate_count": len(results),
        "candidates": results,
        "limitations": [
            "This version uses transcript text and timestamps only.",
            "Scores are explainable heuristics, not predictions of virality.",
            "Visual events, speaker changes, audio energy, and audience retention are not analysed yet.",
        ],
    }
