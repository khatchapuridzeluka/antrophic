"""GradeMate HTTP API: grounded ask + tool act."""
from __future__ import annotations

from functools import lru_cache

from fastapi import FastAPI, Header
from pydantic import BaseModel, Field

from .act import act
from .answer import answer
from .index import load

app = FastAPI(title="GradeMate")


class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@lru_cache(maxsize=1)
def index():
    return load()


@app.post("/ask")
def ask(body: Ask) -> dict:
    return answer(index(), body.question).to_dict()


@app.post("/act")
def act_endpoint(body: Ask, x_instructor_id: str | None = Header(default=None)) -> dict:
    # Stand-in for real sign-in. Header names the caller; the model never sees it.
    return act(body.question, instructor=x_instructor_id).to_dict()
