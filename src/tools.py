"""GradeMate tools behind the contracts in src/contracts.py."""
from __future__ import annotations

import hashlib
import os
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from pydantic import BaseModel

from . import fetch, unpack
from .contracts import Contract, IngestSubmissions, ListSubmissions

COURSE_ROOT = Path(
    os.environ.get(
        "GRADEMATE_COURSE_ROOT",
        Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "course",
    )
)


class ToolFailure(Exception):
    """Expected failure. Message goes back to the model."""


def instructor_key(instructor: str) -> str:
    return hashlib.sha256(instructor.encode()).hexdigest()[:12]


def _course_root() -> Path:
    return Path(os.environ.get("GRADEMATE_COURSE_ROOT", COURSE_ROOT))


def _work_root() -> Path:
    return Path(os.environ.get("GRADEMATE_WORK_DIR", "data/work"))


class SubmissionRow(BaseModel):
    student_id: str
    state: str
    attachment_count: int


class SubmissionList(BaseModel):
    assignment_id: str
    count: int
    rows: list[SubmissionRow]


class IngestSummary(BaseModel):
    assignment_id: str
    total: int
    ok: int
    unreadable: int
    missing: int
    reason_counts: dict[str, int]


def list_submissions(args: ListSubmissions) -> SubmissionList:
    root = _course_root()
    assignment_dir = root / args.assignment_id
    if not (assignment_dir / "roster.json").exists():
        raise ToolFailure(
            f"There is no assignment {args.assignment_id} in the course drop. "
            "Use an id like a01 that exists in the fixture."
        )
    rows = [
        SubmissionRow(**r)
        for r in fetch.list_submissions(args.assignment_id, root)
    ]
    return SubmissionList(assignment_id=args.assignment_id, count=len(rows), rows=rows)


def ingest_submissions(args: IngestSubmissions, instructor: str) -> IngestSummary:
    """`instructor` comes from the signed-in session. The model cannot set it."""
    _ = instructor  # identity is required for the write tool; hashed only in the log
    root = _course_root()
    assignment_dir = root / args.assignment_id
    if not (assignment_dir / "roster.json").exists():
        raise ToolFailure(
            f"There is no assignment {args.assignment_id} in the course drop. "
            "Call list_submissions first with a known id like a01."
        )
    results = unpack.ingest(args.assignment_id, root, _work_root())
    status = Counter(r["status"] for r in results)
    reasons = Counter(r.get("reason") or r["status"] for r in results)
    return IngestSummary(
        assignment_id=args.assignment_id,
        total=len(results),
        ok=status.get("ok", 0),
        unreadable=status.get("unreadable", 0),
        missing=status.get("missing", 0),
        reason_counts=dict(reasons),
    )


@dataclass(frozen=True)
class Tool:
    name: str
    args: type[Contract]
    run: Callable[..., BaseModel]
    writes: bool = False

    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.args.__doc__.strip(),
                "parameters": self.args.model_json_schema(),
            },
        }


TOOLS = {
    t.name: t
    for t in [
        Tool("list_submissions", ListSubmissions, list_submissions),
        Tool("ingest_submissions", IngestSubmissions, ingest_submissions, writes=True),
    ]
}


def tools_for(instructor: str | None) -> dict[str, Tool]:
    """Visitors get read-only tools only."""
    return {n: t for n, t in TOOLS.items() if instructor or not t.writes}
