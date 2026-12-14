"""The only file that talks to a model.

Every call writes one usage line (tokens, cost, latency) to logs/usage.jsonl.
GRADEMATE_OFFLINE=1 routes through src/offline.py: no key, no network.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from openai import OpenAI

from . import offline

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
LOG_PATH = Path(os.environ.get("GRADEMATE_USAGE_LOG", "logs/usage.jsonl"))
CHAT_MODEL = os.environ.get("GRADEMATE_MODEL", "google/gemini-3.8-flash")
EMBED_MODEL = os.environ.get("GRADEMATE_EMBED_MODEL", "openai/text-embedding-3-small")
OFFLINE = os.environ.get("GRADEMATE_OFFLINE") == "1"

PRICES = {
    "google/gemini-3.8-flash": (0.75, 3.75),
    "openai/text-embedding-3-small": (0.02, 0.0),
    offline.MODEL: (0.0, 0.0),
}

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError("OPENROUTER_API_KEY is not set; copy .env.example to .env")
        _client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=key)
    return _client


class _LazyClient:
    def __getattr__(self, name):
        return getattr(get_client(), name)


client = _LazyClient()


def data_url(image: bytes) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(image).decode("ascii")


def ms_since(t0: float) -> int:
    return int((time.perf_counter() - t0) * 1000)


def cost_usd(model: str, tokens_in: int, tokens_out: int) -> float:
    price_in, price_out = PRICES.get(model, (0.0, 0.0))
    return round((tokens_in * price_in + tokens_out * price_out) / 1_000_000, 6)


def log_usage(resp, latency_ms: int = 0, kind: str = "chat", *, ttft_ms: int | None = None) -> dict:
    usage = getattr(resp, "usage", None)
    tokens_in = getattr(usage, "prompt_tokens", 0) or 0
    tokens_out = getattr(usage, "completion_tokens", 0) or 0
    model = getattr(resp, "model", None) or (EMBED_MODEL if kind == "embed" else CHAT_MODEL)
    line = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "kind": kind,
        "model": model,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost_usd": cost_usd(model, tokens_in, tokens_out),
        "latency_ms": latency_ms,
    }
    if kind == "stream":
        line["ttft_ms"] = ttft_ms
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a") as f:
        f.write(json.dumps(line) + "\n")
    if os.environ.get("GRADEMATE_VERBOSE") == "1":
        print(json.dumps(line), file=sys.stderr)
    return line


def complete_json(
    prompt: str, image: bytes | None = None, schema: dict | None = None, *,
    model: str | None = None, timeout: float | None = None,
) -> dict:
    if OFFLINE:
        t0 = time.perf_counter()
        out, resp = offline.complete_json(prompt)
        log_usage(resp, latency_ms=ms_since(t0))
        return out
    content: list[dict] = [{"type": "text", "text": prompt}]
    if image is not None:
        content.append({"type": "image_url", "image_url": {"url": data_url(image)}})
    t0 = time.perf_counter()
    chat = client if timeout is None else client.with_options(timeout=timeout, max_retries=0)
    resp = chat.chat.completions.create(
        model=model or CHAT_MODEL,
        messages=[{"role": "user", "content": content}],
        response_format={"type": "json_schema",
                         "json_schema": {"name": "reply", "schema": schema or {}, "strict": True}},
        temperature=0,
    )
    log_usage(resp, latency_ms=ms_since(t0))
    return json.loads(resp.choices[0].message.content)


def embed(texts: list[str]) -> np.ndarray:
    if OFFLINE:
        return offline.embed(texts, log=log_usage)
    t0 = time.perf_counter()
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    log_usage(resp, latency_ms=ms_since(t0), kind="embed")
    v = np.array([d.embedding for d in resp.data], dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def stream_json(prompt: str, *, schema: dict, report, model=None, timeout=None) -> dict:
    """Collect a structured model stream before unverified text reaches a client."""
    t0 = time.perf_counter()
    if OFFLINE:
        payload, response = offline.complete_json(prompt)
        report(log_usage(response, latency_ms=ms_since(t0), kind="stream", ttft_ms=ms_since(t0)))
        return payload

    chat = client if timeout is None else client.with_options(timeout=timeout, max_retries=0)
    pieces = []
    ttft = None
    response = None
    with chat.chat.completions.create(
        model=model or CHAT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_schema", "json_schema": {"name": "reply", "schema": schema, "strict": True}},
        temperature=0,
        stream=True,
        stream_options={"include_usage": True},
    ) as chunks:
        for chunk in chunks:
            response = chunk
            if chunk.choices and chunk.choices[0].delta.content:
                if ttft is None:
                    ttft = ms_since(t0)
                pieces.append(chunk.choices[0].delta.content)
    report(log_usage(response, latency_ms=ms_since(t0), kind="stream", ttft_ms=ttft))
    return json.loads("".join(pieces))


def complete_tools(messages: list[dict], tools: list[dict]) -> dict:
    """One model turn that may ask for tools. The model only asks; act.py decides."""
    if OFFLINE:
        t0 = time.perf_counter()
        msg, resp = offline.complete_tools(messages, tools)
        log_usage(resp, latency_ms=ms_since(t0))
        return msg
    t0 = time.perf_counter()
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto",
        temperature=0,
    )
    log_usage(resp, latency_ms=ms_since(t0))
    m = resp.choices[0].message
    calls = [
        {"id": c.id, "name": c.function.name, "arguments": c.function.arguments or "{}"}
        for c in (m.tool_calls or [])
    ]
    extra = getattr(m, "model_extra", None) or {}
    return {
        "content": m.content,
        "tool_calls": calls,
        "reasoning_details": extra.get("reasoning_details"),
    }


def embed_model_name() -> str:
    return offline.MODEL if OFFLINE else EMBED_MODEL
