"""Instructor traces in the tool log, and how they are removed."""
from __future__ import annotations

import json

from .act import TOOL_LOG
from .tools import instructor_key


def delete_instructor_traces(instructor: str, path=None) -> int:
    """Remove every tool-log line whose hashed instructor matches. Returns how many lines were removed."""
    log = path or TOOL_LOG
    if not log.exists():
        return 0
    key = instructor_key(instructor)
    kept = []
    removed = 0
    for line in log.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("instructor") == key:
            removed += 1
        else:
            kept.append(line)
    log.write_text(("\n".join(kept) + "\n") if kept else "", encoding="utf-8")
    return removed
