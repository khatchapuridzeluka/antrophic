"""Function calling: the model asks for a tool; our code decides whether it runs."""
from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from pydantic import ValidationError

from .guard import allow
from .llm import complete_tools, ms_since
from .tools import Tool, ToolFailure, instructor_key, tools_for

MAX_ROUNDS = 3
TOOL_LOG = Path(os.environ.get("GRADEMATE_TOOL_LOG", "logs/tools.jsonl"))

SYSTEM = """You are GradeMate, a grading assistant for programming instructors.
Use a tool whenever the question needs live course data or an action.
Never invent a tool result. If a tool returns an error, fix arguments once or explain the problem.
Identity of the instructor is never a tool argument."""


@dataclass
class Reply:
    status: str
    text: str
    calls: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def brief(e: ValidationError) -> str:
    return "; ".join(
        f"{'.'.join(map(str, x['loc'])) or 'arguments'}: {x['msg']}" for x in e.errors()
    )


def call_tool(call: dict, allowed: dict[str, Tool], instructor: str | None) -> dict:
    t0 = time.perf_counter()
    tool = allowed.get(call["name"])
    if tool is None:
        return _log(call, instructor, t0, error=f"no tool named {call['name']!r} is available")
    try:
        args = tool.args.model_validate_json(call["arguments"] or "{}")
    except ValidationError as e:
        return _log(call, instructor, t0, error=f"invalid arguments: {brief(e)}")
    try:
        out = tool.run(args, instructor=instructor) if tool.writes else tool.run(args)
    except ToolFailure as e:
        return _log(call, instructor, t0, error=str(e))
    return _log(call, instructor, t0, result=out.model_dump(mode="json"))


def act(question: str, instructor: str | None = None, llm=complete_tools) -> Reply:
    return run_turn(question, instructor, llm)


def run_turn(question, instructor, llm, *, rounds=MAX_ROUNDS, dispatch=call_tool, system=SYSTEM) -> Reply:
    who = instructor or "visitor"
    if not allow(who):
        return Reply("stopped", "Slow down.", [])
    allowed = tools_for(instructor)
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": question},
    ]
    calls: list[dict] = []
    for _ in range(rounds):
        msg = llm(messages, [t.schema() for t in allowed.values()])
        if not msg["tool_calls"]:
            return Reply("answered", msg["content"] or "", calls)
        messages.append(as_assistant(msg))
        for call in msg["tool_calls"]:
            outcome = dispatch(call, allowed, instructor)
            calls.append(outcome)
            messages.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "content": json.dumps(outcome.get("result") or {"error": outcome["error"]}),
            })
    return Reply(
        "stopped",
        f"I couldn't finish that in {rounds} steps. Nothing else was changed.",
        calls,
    )


def as_assistant(msg: dict) -> dict:
    out = {
        "role": "assistant",
        "content": msg["content"],
        "tool_calls": [
            {
                "id": c["id"],
                "type": "function",
                "function": {"name": c["name"], "arguments": c["arguments"]},
            }
            for c in msg["tool_calls"]
        ],
    }
    if msg.get("reasoning_details"):
        out["reasoning_details"] = msg["reasoning_details"]
    return out


def _log(
    call: dict,
    instructor: str | None,
    t0: float,
    result: dict | None = None,
    error: str | None = None,
) -> dict:
    line = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tool": call["name"],
        "arguments": call["arguments"],
        "ok": error is None,
        "error": error,
        "instructor": instructor_key(instructor) if instructor else None,
        "latency_ms": ms_since(t0),
    }
    TOOL_LOG.parent.mkdir(parents=True, exist_ok=True)
    with TOOL_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")
    return {**line, "result": result}
