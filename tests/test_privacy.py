import json

from src.act import call_tool
from src.privacy import delete_instructor_traces
from src.tools import instructor_key, tools_for


def test_delete_instructor_traces_removes_only_that_hash(tmp_path, monkeypatch):
    log = tmp_path / "tools.jsonl"
    monkeypatch.setenv("GRADEMATE_TOOL_LOG", str(log))
    from src import act
    monkeypatch.setattr(act, "TOOL_LOG", log)
    call = {"id": "c1", "name": "list_submissions", "arguments": '{"assignment_id": "a01"}'}
    call_tool(call, tools_for("inst-a"), "inst-a")
    call_tool(call, tools_for("inst-b"), "inst-b")
    removed = delete_instructor_traces("inst-a", path=log)
    assert removed == 1
    rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert rows[0]["instructor"] == instructor_key("inst-b")
    assert instructor_key("inst-a") not in log.read_text(encoding="utf-8")
