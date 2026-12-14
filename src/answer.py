"""Grounded generation: answer from retrieved sources, cite them, or refuse."""
from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from .guard import RULE, fence
from .index import Index
from .llm import embed_model_name
from .retrieve import Hit, hybrid
from .router import ModelUnavailable, complete_grounded

DEFAULT_MIN_SCORE = {"openai/text-embedding-3-small": 0.25, "offline/trigram-hash": 0.25}
ANSWER_LOG = Path(os.environ.get("GRADEMATE_ANSWER_LOG", "logs/answers.jsonl"))
REFUSAL = "I can't answer that from GradeMate's course sources."


def min_score() -> float:
    env = os.environ.get("GRADEMATE_MIN_SCORE")
    return float(env) if env else DEFAULT_MIN_SCORE.get(embed_model_name(), 0.25)


class Reply(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answer: str
    citations: list[int]
    grounded: bool


PROMPT = """Answer the QUESTION using only the SOURCES.
End every sentence with the number of the source it came from, like [2].
If the sources do not answer the question, set grounded to false
and say what is missing. Never use outside knowledge.
""" + RULE + """

SOURCES:
{sources}

QUESTION: {question}"""


@dataclass
class Answer:
    status: str
    text: str
    sources: list[dict] = field(default_factory=list)
    reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def format_sources(hits: list[Hit]) -> str:
    return "\n\n".join(
        fence(f"[{n}] {h.chunk.title} · {h.chunk.section}\n{h.chunk.text}")
        for n, h in enumerate(hits, start=1)
    )


def check_citations(reply: Reply, n_sources: int) -> str | None:
    markers = {int(m) for m in re.findall(r"\[(\d+)\]", reply.answer)}
    if not reply.citations or not markers:
        return "answer has no citations"
    unknown = (markers | set(reply.citations)) - set(range(1, n_sources + 1))
    if unknown:
        return f"cites sources that were never retrieved: {sorted(unknown)}"
    if markers != set(reply.citations):
        return "citation list and [n] markers disagree"
    sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", reply.answer.strip()) if s]
    uncited = [s for s in sentences if not re.search(r"\[\d+\]", s)]
    if uncited:
        return f"uncited sentence: {uncited[0][:60]!r}"
    return None


def refuse(reason: str) -> Answer:
    return Answer("refused", REFUSAL, reason=reason)


def cite(hits: list[Hit], citations: list[int]) -> list[dict]:
    return [
        {
            "n": n,
            "chunk_id": hits[n - 1].chunk.id,
            "doc_id": hits[n - 1].chunk.doc_id,
            "title": hits[n - 1].chunk.title,
            "section": hits[n - 1].chunk.section,
        }
        for n in sorted(set(citations))
        if 1 <= n <= len(hits)
    ]


def answer(
    index: Index,
    question: str,
    k: int = 5,
    retrieve=hybrid,
    llm=complete_grounded,
    check: bool = True,
) -> Answer:
    hits = retrieve(index, question, k=k)

    def done(result: Answer) -> Answer:
        return _log(question, k, hits, result)

    best = max((h.score for h in hits), default=0.0)
    if best < min_score():
        return done(refuse(f"best match {best:.2f} below threshold"))
    try:
        raw = llm(PROMPT.format(sources=format_sources(hits), question=question),
                  schema=Reply.model_json_schema())
    except ModelUnavailable:
        return done(refuse("The answer service is temporarily unavailable. Please try again shortly."))
    reply = Reply.model_validate(raw)
    if not reply.grounded:
        return done(refuse("model: sources do not answer it"))
    problem = check_citations(reply, n_sources=len(hits)) if check else None
    if problem:
        return done(refuse(problem))
    return done(Answer("answered", reply.answer, cite(hits, reply.citations)))


def _log(question: str, k: int, hits: list[Hit], result: Answer) -> Answer:
    line = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "question": question,
        "status": result.status,
        "reason": result.reason,
        "k": k,
        "best_score": round(max((h.score for h in hits), default=0.0), 3),
        "retrieved": [h.chunk.id for h in hits],
        "cited": [s["chunk_id"] for s in result.sources],
    }
    ANSWER_LOG.parent.mkdir(parents=True, exist_ok=True)
    with ANSWER_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")
    return result
