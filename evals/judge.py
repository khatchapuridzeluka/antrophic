"""Score source support for answers that passed the deterministic golden checks."""
from __future__ import annotations

import json
import os

from pydantic import BaseModel, ConfigDict, Field

from src.guard import RULE, fence
from src.llm import OFFLINE, complete_json

JUDGE_MODEL = "offline/source-support" if OFFLINE else os.environ.get("GRADEMATE_JUDGE_MODEL", "openai/gpt-4.1-mini")
THRESHOLD = 0.70


class Verdict(BaseModel):
    model_config = ConfigDict(extra="forbid")
    score: float = Field(ge=0, le=1)
    reason: str


def judge(question: str, sources: str, answer: str, must_mention: list[str] | None = None) -> tuple[float, str]:
    if not answer.strip():
        return 0.0, "empty answer"
    if not sources.strip():
        return 0.0, "no cited source text"

    if not OFFLINE:
        rubric = (
            "GradeMate answers instructors from course sources. Give 1 for a direct answer "
            "whose claims are all supported, 0.5 for an incomplete but supported answer, "
            "and 0 for a wrong or unsupported claim. Explain your score briefly. " + RULE
        )
        evidence = fence(json.dumps({"question": question, "sources": sources, "answer": answer}))
        raw = complete_json(f"{rubric}\n\n{evidence}", schema=Verdict.model_json_schema(), model=JUDGE_MODEL)
        verdict = Verdict.model_validate(raw)
        return verdict.score, verdict.reason

    phrases = [p.casefold() for p in (must_mention or [])]
    missing = [p for p in phrases if p not in answer.casefold() or p not in sources.casefold()]
    if missing:
        return 0.0, "required phrase missing from the answer or cited sources: " + ", ".join(missing)
    return 1.0, "required phrases appear in the answer and cited sources"
