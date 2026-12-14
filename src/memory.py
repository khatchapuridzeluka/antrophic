"""Expiring, instructor-scoped conversation memory for the supervised API."""
from __future__ import annotations

import hashlib
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

TURN_TTL_S = 3600
ASSIGNMENT_TTL_S = 86400
MAX_TURNS = 6


def _key(instructor: str) -> str:
    return hashlib.sha256(instructor.encode()).hexdigest()


class Memory:
    def __init__(self, path: Path | None = None, clock=time.time):
        self.path = path or Path(os.environ.get("GRADEMATE_MEMORY_DB", "data/memory.sqlite3"))
        self.clock = clock

    @contextmanager
    def _db(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path)
        try:
            with connection:
                connection.execute("""CREATE TABLE IF NOT EXISTS turns (
                    id INTEGER PRIMARY KEY, owner TEXT, session TEXT, question TEXT,
                    answer TEXT, expires REAL)
                """)
                connection.execute("""CREATE TABLE IF NOT EXISTS assignments (
                    owner TEXT, session TEXT, assignment TEXT, expires REAL,
                    PRIMARY KEY (owner, session))
                """)
                yield connection
        finally:
            connection.close()

    def remember_turn(self, instructor: str, session: str, question: str, answer: str) -> None:
        owner = _key(instructor)
        with self._db() as db:
            db.execute("INSERT INTO turns (owner, session, question, answer, expires) VALUES (?, ?, ?, ?, ?)",
                       (owner, session, question, answer, self.clock() + TURN_TTL_S))
            db.execute("""DELETE FROM turns WHERE owner = ? AND session = ? AND id NOT IN (
                       SELECT id FROM turns WHERE owner = ? AND session = ? ORDER BY id DESC LIMIT ?)""",
                       (owner, session, owner, session, MAX_TURNS))

    def remember_assignment(self, instructor: str, session: str, assignment: str) -> None:
        with self._db() as db:
            db.execute("INSERT OR REPLACE INTO assignments VALUES (?, ?, ?, ?)",
                       (_key(instructor), session, assignment, self.clock() + ASSIGNMENT_TTL_S))

    def read(self, instructor: str, session: str) -> dict:
        scope = (_key(instructor), session, self.clock())
        with self._db() as db:
            turns = db.execute("SELECT question, answer FROM turns WHERE owner = ? AND session = ? AND expires > ? ORDER BY id", scope)
            assignment = db.execute("SELECT assignment FROM assignments WHERE owner = ? AND session = ? AND expires > ?", scope).fetchone()
            return {"turns": [{"question": question, "answer": answer} for question, answer in turns],
                    "assignment_id": assignment[0] if assignment else None}

    def forget(self, instructor: str, session: str) -> dict:
        scope = (_key(instructor), session)
        with self._db() as db:
            turns = db.execute("DELETE FROM turns WHERE owner = ? AND session = ?", scope).rowcount
            assignments = db.execute("DELETE FROM assignments WHERE owner = ? AND session = ?", scope).rowcount
        return {"turns": turns, "assignments": assignments}

    def expire(self) -> int:
        scope = (self.clock(),)
        with self._db() as db:
            turns = db.execute("DELETE FROM turns WHERE expires <= ?", scope).rowcount
            assignments = db.execute("DELETE FROM assignments WHERE expires <= ?", scope).rowcount
        return turns + assignments
