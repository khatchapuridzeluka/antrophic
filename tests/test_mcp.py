"""The MCP door: same contracts, annotations, identity from the server."""
import asyncio

import pytest
from mcp import Client

from src import tools
from src.mcp_server import mcp


def run(coro):
    return asyncio.run(coro)


async def listed():
    async with Client(mcp) as c:
        return {t.name: t for t in (await c.list_tools()).tools}


async def call(name, args):
    async with Client(mcp) as c:
        return await c.call_tool(name, args)


def strip(schema):
    return {
        k: {kk: vv for kk, vv in v.items() if kk != "title"}
        for k, v in schema["properties"].items()
    }


def test_same_tools_through_both_doors():
    assert set(run(listed())) == set(tools.TOOLS)


@pytest.mark.parametrize("name", sorted(tools.TOOLS))
def test_both_doors_describe_the_arguments_identically(name):
    mcp_schema = run(listed())[name].input_schema
    fc_schema = tools.TOOLS[name].schema()["function"]["parameters"]
    assert strip(mcp_schema) == strip(fc_schema)
    assert set(mcp_schema.get("required", [])) == set(fc_schema.get("required", []))


def test_annotations_mark_reads_and_the_write():
    t = run(listed())
    assert t["list_submissions"].annotations.read_only_hint is True
    assert t["ingest_submissions"].annotations.read_only_hint is False
    assert t["ingest_submissions"].annotations.destructive_hint is False


def test_bad_arguments_are_rejected_by_the_sdk():
    r = run(call("list_submissions", {"assignment_id": "../etc"}))
    assert r.is_error


def test_expected_failure_reaches_the_model_as_text():
    r = run(call("list_submissions", {"assignment_id": "a99"}))
    assert r.is_error and "no assignment a99" in r.content[0].text.lower()


def test_ingest_needs_a_signed_in_instructor():
    r = run(call("ingest_submissions", {"assignment_id": "a01"}))
    assert r.is_error and "Not signed in" in r.content[0].text


def test_instructor_comes_from_the_server_not_the_model(monkeypatch, tmp_path):
    monkeypatch.setenv("GRADEMATE_INSTRUCTOR", "inst1")
    monkeypatch.setenv("GRADEMATE_WORK_DIR", str(tmp_path / "work"))
    assert "instructor" not in run(listed())["ingest_submissions"].input_schema["properties"]
    r = run(call("ingest_submissions", {"assignment_id": "a01", "instructor": "other"}))
    assert not r.is_error
    assert r.structured_content["assignment_id"] == "a01"
    assert r.structured_content["total"] == 8
