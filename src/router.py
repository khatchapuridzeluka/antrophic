"""Route grounded Q&A around transient model outages without storing prompts."""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from openai import APIConnectionError, APIStatusError

from .llm import CHAT_MODEL, OFFLINE, complete_json, ms_since

TIMEOUT_S = 12.0
LOG_PATH = Path(os.environ.get("GRADEMATE_ROUTER_LOG", "logs/router.jsonl"))


class ModelUnavailable(RuntimeError):
    """Every configured model encountered a transient failure."""


def complete_grounded(prompt: str, *, schema: dict, call=complete_json) -> dict:
    if OFFLINE:
        return call(prompt, schema=schema)

    fallback = os.environ.get("GRADEMATE_FALLBACK_MODEL", "anthropic/claude-haiku-4.5")
    models = dict.fromkeys(model for model in (CHAT_MODEL, fallback) if model)
    for position, model in enumerate(models, start=1):
        started = time.perf_counter()
        try:
            result = call(prompt, schema=schema, model=model, timeout=TIMEOUT_S)
        except (APIConnectionError, APIStatusError) as error:
            if isinstance(error, APIStatusError) and error.status_code not in {408, 429, 500, 502, 503, 504}:
                raise
            _record("failed", model=model, position=position, latency_ms=ms_since(started))
        else:
            _record("ok", model=model, position=position, latency_ms=ms_since(started))
            return result
    _record("exhausted")
    raise ModelUnavailable


def _record(outcome: str, **fields) -> None:
    row = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "outcome": outcome, **fields}
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row) + "\n")
