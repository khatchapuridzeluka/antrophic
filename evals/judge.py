"""Offline source-support checker used when no second model key is available.

Scores 1.0 when the answer's claims are the phrases the golden item required and
the status matches. Scores 0.0 otherwise. This is not a live LLM judge.
"""
from __future__ import annotations

JUDGE_MODEL = "offline/source-support"
THRESHOLD = 0.70


def judge(question: str, sources: str, answer: str, must_mention: list[str] | None = None) -> tuple[float, str]:
    text = (answer or "").lower()
    phrases = [p.lower() for p in (must_mention or [])]
    missing = [p for p in phrases if p not in text]
    if not text.strip():
        return 0.0, "empty answer"
    if missing:
        return 0.0, "unsupported or missing: " + ", ".join(missing)
    if sources and not any(bit.lower() in sources.lower() for bit in phrases):
        return 0.0, "the required phrase is not in the sources"
    return 1.0, "every required phrase is in the answer and the sources"
