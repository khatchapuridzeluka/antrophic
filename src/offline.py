"""Offline stand-ins for model calls when GRADEMATE_OFFLINE=1.

Used by tests and CI: no key, no network, no cost. Not a real model.
"""
from __future__ import annotations

import hashlib
import re
from types import SimpleNamespace

import numpy as np

from .guard import FENCE

MODEL = "offline/trigram-hash"
DIMS = 512

STOP = set("""a an and are as at be by can do does for from has have how i if in is it me my
of on or the there this to was what when where which who will with you your our we any about
after before into than that then them they these those up""".split())


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def _vector(text: str) -> np.ndarray:
    v = np.zeros(DIMS, dtype=np.float32)
    for w in words(text):
        padded = f" {w} "
        for i in range(len(padded) - 2):
            h = int(hashlib.md5(padded[i:i + 3].encode()).hexdigest(), 16)
            v[h % DIMS] += 1.0
    n = np.linalg.norm(v)
    return v / n if n else v


def embed(texts: list[str], log) -> np.ndarray:
    tokens = sum(len(t.split()) for t in texts)
    log(SimpleNamespace(model=MODEL, usage=SimpleNamespace(prompt_tokens=tokens, completion_tokens=0)),
        latency_ms=0, kind="embed")
    return np.stack([_vector(t) for t in texts])


_SOURCE = re.compile(r"^\[(\d+)\] (.*?)\n(.*?)(?=^\[\d+\] |\Z)", re.S | re.M)


def stems(text: str) -> set[str]:
    return {w[:4] for w in words(text)}


def complete_tools(messages: list[dict], tools: list[dict]) -> tuple[dict, SimpleNamespace]:
    """Tiny offline stand-in: pick list_submissions / ingest_submissions from keywords."""
    import json

    names = {t["function"]["name"] for t in tools}
    last_user = max(i for i, m in enumerate(messages) if m["role"] == "user")
    q = (messages[last_user]["content"] or "").lower()
    results = [json.loads(m["content"]) for m in messages[last_user + 1:] if m["role"] == "tool"]
    call = None
    content = None
    if results:
        content = "Done. " + " ".join(str(r) for r in results)[:400]
    elif "ingest" in q or "unpack" in q:
        if "ingest_submissions" in names:
            call = ("ingest_submissions", {"assignment_id": "a01"})
        else:
            content = "Please sign in first: ingest is only for a signed-in instructor."
    elif "list" in q or "submission" in q or "roster" in q:
        if "list_submissions" in names:
            call = ("list_submissions", {"assignment_id": "a01"})
        else:
            content = "list_submissions is not available."
    else:
        content = "I can list submissions or ingest an assignment. Which would you like?"
    calls = [] if call is None else [
        {"id": f"call_{len(messages)}", "name": call[0], "arguments": json.dumps(call[1])}
    ]
    out = {"content": content, "tool_calls": calls, "reasoning_details": None}
    resp = SimpleNamespace(
        model=MODEL,
        usage=SimpleNamespace(
            prompt_tokens=sum(len(str(m.get("content") or "").split()) for m in messages)
            + 40 * len(tools),
            completion_tokens=len((content or json.dumps(calls)).split()),
        ),
    )
    return out, resp


def complete_json(prompt: str) -> tuple[dict, SimpleNamespace]:
    # Image-extraction prompts do not contain SOURCES / QUESTION; return empty fields.
    if "SOURCES:" not in prompt or "QUESTION:" not in prompt:
        out = {
            "kind": {"value": None, "evidence": None, "confidence": 0.0},
            "title": {"value": None, "evidence": None, "confidence": 0.0},
            "visible_text": {"value": None, "evidence": None, "confidence": 0.0},
            "error_text": {"value": None, "evidence": None, "confidence": 0.0},
            "relevance": {"value": None, "evidence": None, "confidence": 0.0},
        }
        resp = SimpleNamespace(model=MODEL, usage=SimpleNamespace(
            prompt_tokens=len(prompt.split()), completion_tokens=0))
        return out, resp

    head, question = prompt.split("QUESTION:", 1)
    # Citation requests describe the output format, not the facts to look up.
    question = re.sub(r"\?\s+cite (?:that number|the source|your answer)\.?\s*$", "?", question, flags=re.I)
    q = stems(question)
    cited, parts = [], []
    for n, header, body in _SOURCE.findall(head):
        body = body.replace(FENCE, "").strip()
        overlap = len(q & stems(header + " " + body)) / max(1, len(q))
        if overlap >= 0.6 and len(cited) < 2:
            sentences = re.split(r"(?<=[.!?])\s+", body.strip())
            ranked = sorted(sentences, key=lambda s: -len(q & stems(s)))[:2]
            cited.append(int(n))
            parts += [f"{s.rstrip('.')} [{n}]." for s in sentences if s in ranked]
    out = ({"answer": " ".join(parts), "citations": cited, "grounded": True} if cited else
           {"answer": "The sources do not say.", "citations": [], "grounded": False})
    resp = SimpleNamespace(model=MODEL, usage=SimpleNamespace(
        prompt_tokens=len(prompt.split()), completion_tokens=len(out["answer"].split())))
    return out, resp
