import json

from fastapi.testclient import TestClient

from src import app
from src.answer import Answer
from src import llm
from src.memory import ASSIGNMENT_TTL_S, TURN_TTL_S, Memory


def test_memory_scope_expiry_and_physical_deletion(tmp_path):
    now = [100.0]
    memory = Memory(tmp_path / "memory.sqlite3", clock=lambda: now[0])
    memory.remember_turn("instructor-a", "session-a", "When is it due?", "Friday.")
    memory.remember_assignment("instructor-a", "session-a", "a01")
    assert memory.read("instructor-b", "session-a") == {"turns": [], "assignment_id": None}
    assert memory.read("instructor-a", "session-b") == {"turns": [], "assignment_id": None}
    assert memory.read("instructor-a", "session-a")["turns"][0]["answer"] == "Friday."

    now[0] = 100 + TURN_TTL_S
    assert memory.read("instructor-a", "session-a") == {"turns": [], "assignment_id": "a01"}
    assert memory.expire() == 1
    assert memory.forget("instructor-a", "session-a") == {"turns": 0, "assignments": 1}
    assert memory.forget("instructor-a", "session-a") == {"turns": 0, "assignments": 0}
    memory.remember_assignment("instructor-a", "session-a", "a02")
    now[0] += ASSIGNMENT_TTL_S
    assert memory.read("instructor-a", "session-a")["assignment_id"] is None
    assert memory.expire() == 1


def test_chat_only_reuses_history_from_the_authenticated_session(monkeypatch, tmp_path):
    monkeypatch.setenv("GRADEMATE_MEMORY_DB", str(tmp_path / "memory.sqlite3"))
    monkeypatch.setenv("GRADEMATE_INSTRUCTOR", "memory-fixture")
    monkeypatch.setenv("GRADEMATE_PLAN_TOKEN", "test-token")
    monkeypatch.setattr(app, "index", lambda: None)
    questions = []

    def answer(index, question):
        questions.append(question)
        return Answer("answered", "Synthetic answer [1].")

    monkeypatch.setattr(app, "answer", answer)
    client = TestClient(app.app)
    a = {"Authorization": "Bearer test-token", "X-Session": "synthetic-session-a"}
    b = {**a, "X-Session": "synthetic-session-b"}
    assert client.put("/me/memory/assignment", headers=a, json={"assignment_id": "a01"}).status_code == 200
    assert client.post("/chat", headers=a, json={"question": "Explain tests", "remember": True}).status_code == 200
    follow_up = {"question": "And the deadline?", "follow_up": True}
    assert client.post("/chat", headers=b, json=follow_up).status_code == 200
    assert questions[-1] == "And the deadline?"
    assert client.post("/chat", headers=a, json=follow_up).status_code == 200
    assert "Explain tests" in questions[-1] and "Current assignment: a01" in questions[-1]
    assert client.delete("/me/memory", headers=a).json() == {"turns": 1, "assignments": 1}
    assert client.get("/me/memory", headers=a).json() == {"turns": [], "assignment_id": None}


def test_sse_emits_verified_text_and_records_model_usage_once(monkeypatch, tmp_path, index):
    monkeypatch.setenv("GRADEMATE_MEMORY_DB", str(tmp_path / "memory.sqlite3"))
    monkeypatch.setenv("GRADEMATE_INSTRUCTOR", "stream-fixture")
    monkeypatch.setenv("GRADEMATE_PLAN_TOKEN", "test-token")
    monkeypatch.setattr(app, "index", lambda: index)
    usage_log = tmp_path / "usage.jsonl"
    monkeypatch.setattr(llm, "LOG_PATH", usage_log)
    response = TestClient(app.app).post(
        "/chat/stream", headers={"Authorization": "Bearer test-token", "X-Session": "stream-fixture-session"},
        json={"question": "How many hours late is a submission still accepted for A01?"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    blocks = response.text.strip().split("\n\n")
    assert blocks[1].startswith("event: token") and blocks[2].startswith("event: done")
    token, done = [json.loads(block.split("\ndata: ", 1)[1]) for block in blocks[1:]]
    assert token["text"] == done["text"] and "48 hours" in token["text"]
    assert done["sources"][0]["doc_id"] == "assignments/a01-brief"
    streams = [json.loads(line) for line in usage_log.read_text().splitlines() if '"kind": "stream"' in line]
    assert streams == [done["usage"]]
    assert done["usage"]["ttft_ms"] >= 0
