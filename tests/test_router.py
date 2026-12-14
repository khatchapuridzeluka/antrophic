import json

import httpx
import pytest
from openai import APIConnectionError, BadRequestError

from src import router
from src.answer import answer


@pytest.fixture
def route(monkeypatch, tmp_path):
    monkeypatch.setattr(router, "OFFLINE", False)
    monkeypatch.setattr(router, "CHAT_MODEL", "test/primary")
    monkeypatch.setenv("GRADEMATE_FALLBACK_MODEL", "test/fallback")
    path = tmp_path / "router.jsonl"
    monkeypatch.setattr(router, "LOG_PATH", path)
    return path


def connection_error():
    return APIConnectionError(request=httpx.Request("POST", "https://example.invalid"))


def test_logged_fallback_receives_the_same_schema_and_timeout(route):
    seen = []

    def call(prompt, *, schema, model, timeout):
        seen.append((prompt, schema, model, timeout))
        if model == "test/primary":
            raise connection_error()
        return {"answer": "A cited reply [1]."}

    schema = {"type": "object"}
    assert router.complete_grounded("course prompt", schema=schema, call=call)["answer"]
    assert seen == [
        ("course prompt", schema, "test/primary", 12.0),
        ("course prompt", schema, "test/fallback", 12.0),
    ]
    lines = route.read_text().splitlines()
    assert [json.loads(line)["outcome"] for line in lines] == ["failed", "ok"]
    assert all("course prompt" not in line for line in lines)


def test_exhausted_models_produce_an_uncited_refusal(route, index):
    def unavailable(*args, **kwargs):
        raise connection_error()

    def llm(prompt, *, schema):
        return router.complete_grounded(prompt, schema=schema, call=unavailable)

    result = answer(index, "How many hours late is a submission still accepted for A01?", llm=llm)
    assert result.status == "refused"
    assert "temporarily unavailable" in result.reason
    assert result.sources == []
    assert json.loads(route.read_text().splitlines()[-1])["outcome"] == "exhausted"


def test_bad_request_is_not_retried(route):
    models = []

    def invalid(*args, model, **kwargs):
        models.append(model)
        request = httpx.Request("POST", "https://example.invalid")
        raise BadRequestError("bad request", response=httpx.Response(400, request=request), body=None)

    with pytest.raises(BadRequestError):
        router.complete_grounded("course prompt", schema={}, call=invalid)
    assert models == ["test/primary"]
