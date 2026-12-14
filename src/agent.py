"""Supervised assignment intake, with in-memory proposals claimed once."""
from __future__ import annotations

from dataclasses import dataclass
from secrets import token_urlsafe
from threading import Lock
from time import monotonic

from pydantic import ValidationError

from .act import SYSTEM, Reply, brief, call_tool, run_turn
from .contracts import IngestSubmissions
from .llm import complete_tools
from .tools import instructor_key, tools_for

MAX_ROUNDS = 4
PLAN_LIFETIME_S = 600
MAX_PENDING = 256
INGEST = "ingest_submissions"
PLAN_PROMPT = SYSTEM + " Prepare assignment intake. Ingest is proposed for instructor approval."


@dataclass(frozen=True)
class Pending:
    owner: str
    expires_at: float
    call: dict


_pending: dict[str, Pending] = {}
_lock = Lock()


def _expire(now: float) -> None:
    for action_id in [key for key, plan in _pending.items() if plan.expires_at <= now]:
        del _pending[action_id]


def run(goal: str, instructor: str, llm=complete_tools) -> Reply:
    proposals: list[dict] = []

    def dispatch(call, allowed, identity):
        if call["name"] != INGEST or INGEST not in allowed:
            return call_tool(call, allowed, identity)
        try:
            arguments = IngestSubmissions.model_validate_json(call["arguments"] or "{}")
        except ValidationError as error:
            return {"error": brief(error)}
        if any(item["assignment_id"] == arguments.assignment_id for item in proposals):
            return {"result": {"status": "needs_confirmation"}}
        now = monotonic()
        with _lock:
            _expire(now)
            if len(_pending) >= MAX_PENDING:
                return {"error": "Too many pending proposals. Try again after they expire."}
            action_id = token_urlsafe(24)
            canonical = {**call, "arguments": arguments.model_dump_json()}
            _pending[action_id] = Pending(instructor_key(identity), now + PLAN_LIFETIME_S, canonical)
        proposals.append({"action_id": action_id, "tool": INGEST, "assignment_id": arguments.assignment_id})
        return {"result": {"status": "needs_confirmation"}}

    reply = run_turn(goal, instructor, llm, rounds=MAX_ROUNDS, dispatch=dispatch, system=PLAN_PROMPT)
    if proposals:
        return Reply("needs_confirmation", "Confirm the assignments to ingest.", proposals)
    return reply


def confirm(instructor: str, action_ids: list[str]) -> list[dict]:
    owner = instructor_key(instructor)
    results = []
    for action_id in action_ids:
        with _lock:
            _expire(monotonic())
            plan = _pending.get(action_id)
            if plan is None or plan.owner != owner:
                continue
            del _pending[action_id]
        outcome = call_tool(plan.call, tools_for(instructor), instructor)
        results.append({"action_id": action_id, "ok": outcome["ok"],
                        "result": outcome["result"], "error": outcome["error"]})
    return results
