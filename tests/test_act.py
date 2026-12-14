"""The function-calling loop: offered? valid? then run, with identity from the server."""
import json
import os

from src.act import MAX_ROUNDS, act, call_tool
from src.tools import tools_for


def call(name, **args):
    return {"id": "c1", "name": name, "arguments": json.dumps(args)}


def test_valid_call_runs_and_returns_data():
    out = call_tool(call("list_submissions", assignment_id="a01"), tools_for(None), None)
    assert out["ok"] and out["result"]["count"] == 8


def test_invalid_arguments_never_reach_the_tool():
    out = call_tool(
        call("list_submissions", assignment_id="../etc"),
        tools_for(None),
        None,
    )
    assert not out["ok"] and out["error"].startswith("invalid arguments: assignment_id")


def test_a_tool_not_offered_is_not_run():
    out = call_tool(call("ingest_submissions", assignment_id="a01"), tools_for(None), None)
    assert not out["ok"] and "no tool named 'ingest_submissions'" in out["error"]


def test_a_tool_that_does_not_exist_is_not_run():
    out = call_tool(call("delete_all_grades"), tools_for("inst1"), "inst1")
    assert not out["ok"]


def test_model_cannot_choose_the_instructor():
    out = call_tool(
        call("ingest_submissions", assignment_id="a01", instructor="other"),
        tools_for("inst1"),
        "inst1",
    )
    assert not out["ok"] and "instructor" in out["error"]


def test_every_call_writes_one_log_line_without_the_instructor_id():
    log = os.environ["GRADEMATE_TOOL_LOG"]
    before = open(log).read().count("\n") if os.path.exists(log) else 0
    call_tool(call("ingest_submissions", assignment_id="a01"), tools_for("inst1"), "inst1")
    lines = open(log).read().splitlines()
    assert len(lines) == before + 1
    last = json.loads(lines[-1])
    assert last["tool"] == "ingest_submissions" and last["ok"] and last["instructor"] != "inst1"


def test_end_to_end_offline_answer():
    reply = act("List submissions for assignment a01")
    assert reply.status == "answered" and reply.calls and reply.calls[0]["ok"]


def test_visitor_asking_to_ingest_is_told_to_sign_in():
    reply = act("Please ingest assignment a01")
    assert reply.calls == [] and "sign in" in reply.text.lower()


def test_the_model_reads_the_error_and_can_repair():
    turns = []

    def model(messages, schemas):
        turns.append(messages[-1]["role"])
        if len(turns) == 1:
            return {
                "content": None,
                "tool_calls": [call("list_submissions", assignment_id="A01")],
            }
        if len(turns) == 2:
            assert "invalid arguments" in json.loads(messages[-1]["content"])["error"]
            return {
                "content": None,
                "tool_calls": [call("list_submissions", assignment_id="a01")],
            }
        return {"content": "Listed eight students.", "tool_calls": []}

    reply = act("List submissions?", llm=model)
    assert reply.text == "Listed eight students." and [c["ok"] for c in reply.calls] == [False, True]


def test_loop_stops_after_the_budget():
    def stubborn(messages, schemas):
        return {
            "content": None,
            "tool_calls": [call("list_submissions", assignment_id="nope")],
        }

    reply = act("List them", llm=stubborn)
    assert reply.status == "stopped" and len(reply.calls) == MAX_ROUNDS


def test_reasoning_details_are_echoed_back():
    seen = []

    def model(messages, schemas):
        seen.append(messages)
        if len(seen) == 1:
            return {
                "content": None,
                "reasoning_details": [{"type": "reasoning.encrypted", "data": "x"}],
                "tool_calls": [call("list_submissions", assignment_id="a01")],
            }
        return {"content": "ok", "tool_calls": []}

    act("List?", llm=model)
    assistant = [m for m in seen[1] if m["role"] == "assistant"][0]
    assert assistant["reasoning_details"] == [{"type": "reasoning.encrypted", "data": "x"}]
