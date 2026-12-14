"""GradeMate HTTP API: grounded ask + tool act."""
from __future__ import annotations

from functools import lru_cache
import json
import os
from secrets import compare_digest

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import agent
from .act import act
from .answer import answer
from .index import load
from .llm import stream_json
from .memory import Memory
from .router import complete_grounded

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


class Confirm(BaseModel):
    action_ids: list[str] = Field(min_length=1, max_length=32)


class Chat(Ask):
    remember: bool = False
    follow_up: bool = False


class AssignmentMemory(BaseModel):
    assignment_id: str = Field(pattern=r"^a[0-9]{2}$")


def plan_instructor(authorization: str | None = Header(default=None)) -> str:
    token = os.environ.get("GRADEMATE_PLAN_TOKEN")
    instructor = os.environ.get("GRADEMATE_INSTRUCTOR")
    if not token or not instructor:
        raise HTTPException(status_code=503, detail="Supervised intake is unavailable.")
    if not compare_digest((authorization or "").encode(), f"Bearer {token}".encode()):
        raise HTTPException(status_code=401, detail="Instructor sign-in is required.")
    return instructor


@app.post("/plan")
def plan(body: Ask, instructor: str = Depends(plan_instructor)) -> dict:
    return agent.run(body.question, instructor).to_dict()


@app.post("/plan/confirm")
def confirm(body: Confirm, instructor: str = Depends(plan_instructor)) -> dict:
    return {"actions": agent.confirm(instructor, body.action_ids)}


def session_key(x_session: str = Header(min_length=16, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")) -> str:
    return x_session


@app.post("/chat")
def chat(body: Chat, session: str = Depends(session_key), instructor: str = Depends(plan_instructor)) -> dict:
    return chat_reply(body, session, instructor)


def chat_reply(body: Chat, session: str, instructor: str, **answer_options) -> dict:
    memory = Memory()
    memory.expire()
    context = memory.read(instructor, session)
    parts = [body.question]
    if context["assignment_id"]:
        parts.append(f"Current assignment: {context['assignment_id']}.")
    if body.follow_up and context["turns"]:
        parts.append(f"Previous instructor question: {context['turns'][-1]['question']}")
    reply = answer(index(), "\n".join(parts), **answer_options)
    if body.remember:
        memory.remember_turn(instructor, session, body.question, reply.text)
    return {**reply.to_dict(), "memory": "DELETE /me/memory with this X-Session header"}


@app.post("/chat/stream")
def chat_stream(body: Chat, session: str = Depends(session_key), instructor: str = Depends(plan_instructor)):
    def events():
        usage = {}

        def generate(prompt, *, schema, **options):
            return stream_json(prompt, schema=schema, report=usage.update, **options)

        def llm(prompt, *, schema):
            return complete_grounded(prompt, schema=schema, call=generate)

        yield ": waiting for verified answer\n\n"
        reply = chat_reply(body, session, instructor, llm=llm)
        if reply["text"]:
            yield f"event: token\ndata: {json.dumps({'text': reply['text']})}\n\n"
        yield f"event: done\ndata: {json.dumps({**reply, 'usage': usage or None})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})


@app.get("/me/memory")
def read_memory(session: str = Depends(session_key), instructor: str = Depends(plan_instructor)) -> dict:
    return Memory().read(instructor, session)


@app.put("/me/memory/assignment")
def remember_assignment(body: AssignmentMemory, session: str = Depends(session_key),
                        instructor: str = Depends(plan_instructor)) -> dict:
    memory = Memory()
    memory.expire()
    memory.remember_assignment(instructor, session, body.assignment_id)
    return {"assignment_id": body.assignment_id, "memory": "DELETE /me/memory with this X-Session header"}


@app.delete("/me/memory")
def delete_memory(session: str = Depends(session_key), instructor: str = Depends(plan_instructor)) -> dict:
    return Memory().forget(instructor, session)
