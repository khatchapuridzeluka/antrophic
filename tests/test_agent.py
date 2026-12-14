import json

from fastapi.testclient import TestClient

from src import agent
from src.app import app


def test_ingest_requires_confirmation_and_executes_once(monkeypatch, tmp_path):
    monkeypatch.setenv("GRADEMATE_WORK_DIR", str(tmp_path / "work"))
    monkeypatch.setenv("GRADEMATE_INSTRUCTOR", "plan-test-instructor")
    monkeypatch.setenv("GRADEMATE_PLAN_TOKEN", "test-token")
    client = TestClient(app)
    headers = {"Authorization": "Bearer test-token"}
    proposed = client.post("/plan", json={"question": "Ingest submissions for a01"}, headers=headers)
    assert proposed.status_code == 200
    assert proposed.json()["status"] == "needs_confirmation"
    proposal, = proposed.json()["calls"]
    assert proposal["assignment_id"] == "a01"
    assert not (tmp_path / "work").exists()

    request = {"action_ids": [proposal["action_id"]]}
    assert client.post("/plan/confirm", json=request).status_code == 401
    assert agent.confirm("a-different-test-instructor", request["action_ids"]) == []
    confirmed = client.post("/plan/confirm", json=request, headers=headers)
    result, = confirmed.json()["actions"]
    assert result["ok"] and result["result"]["assignment_id"] == "a01"
    assert (tmp_path / "work" / "a01").exists()
    assert client.post("/plan/confirm", json=request, headers=headers).json() == {"actions": []}


def test_the_model_cannot_exceed_four_rounds():
    calls = []

    def llm(messages, tools):
        calls.append(messages)
        return {"content": None, "tool_calls": [{
            "id": str(len(calls)), "name": "list_submissions",
            "arguments": json.dumps({"assignment_id": "a01"}),
        }]}

    result = agent.run("Check assignment intake", "round-limit-fixture", llm=llm)
    assert result.status == "stopped"
    assert len(calls) == 4
