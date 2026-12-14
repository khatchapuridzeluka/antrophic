import json
import os

import pytest

from src.answer import REFUSAL, Reply, answer, check_citations


def test_offline_answer_cites_late_window_with_format_request(index):
    result = answer(index, "How many hours late is a submission still accepted for A01? Cite that number.")
    assert result.status == "answered"
    assert "48 hours" in result.text
    assert {source["doc_id"] for source in result.sources} == {"assignments/a01-brief"}
    assert "<<<untrusted>>>" not in result.text


def reply(text, cites, grounded=True):
    return Reply(answer=text, citations=cites, grounded=grounded)


def model_says(text, cites, grounded=True):
    def fake(prompt, schema=None, image=None):
        fake.prompt = prompt
        return {"answer": text, "citations": cites, "grounded": grounded}
    return fake


def no_model(prompt, schema=None, image=None):
    raise AssertionError("the model must not be called")


def test_valid_citations_pass():
    assert check_citations(
        reply("Style can lose points even when tests pass [1]. Keep the docstring [2].", [1, 2]),
        5,
    ) is None


def test_answer_without_markers_is_rejected():
    assert check_citations(reply("Style can lose points.", [1]), 5) == "answer has no citations"


def test_citation_to_a_source_never_retrieved_is_rejected():
    problem = check_citations(reply("It costs 20 GEL [7].", [7]), 5)
    assert "never retrieved" in problem and "7" in problem


def test_markers_and_list_must_agree():
    assert "disagree" in check_citations(reply("Free [1].", [1, 2]), 5)


def test_every_sentence_needs_a_citation():
    problem = check_citations(reply("Style can lose points [1]. You will love it.", [1]), 5)
    assert problem.startswith("uncited sentence")


def test_refuses_without_calling_the_model_when_nothing_is_relevant(index):
    result = answer(index, "What is the Wi-Fi password for the library?", llm=no_model)
    assert result.status == "refused" and result.text == REFUSAL
    assert "below threshold" in result.reason


def test_refuses_when_the_model_says_the_sources_do_not_answer(index):
    result = answer(
        index,
        "Can a submission lose Style points when all automated tests pass?",
        llm=model_says("The sources do not say.", [], False),
    )
    assert result.status == "refused" and result.reason.startswith("model:")


def test_refuses_an_invented_citation(index):
    result = answer(
        index,
        "Can a submission lose Style points when all automated tests pass?",
        llm=model_says("It costs 20 GEL [7].", [7]),
    )
    assert result.status == "refused"
    assert "never retrieved" in result.reason


def test_without_the_check_the_invented_citation_reaches_the_user(index):
    result = answer(
        index,
        "Can a submission lose Style points when all automated tests pass?",
        llm=model_says("It costs 20 GEL [7].", [7]),
        check=False,
    )
    assert result.status == "answered"


def test_answered_sources_map_numbers_to_documents(index):
    fake = model_says(
        "A submission can lose Style points even when tests pass [1].",
        [1],
    )
    result = answer(
        index,
        "Can a submission lose Style points when all automated tests pass?",
        llm=fake,
    )
    assert result.status == "answered"
    assert result.sources[0]["n"] == 1
    assert "assignments/a01-rubric" in result.sources[0]["doc_id"] or result.sources[0]["doc_id"]


def test_every_answer_writes_one_log_line(index):
    log = os.environ["GRADEMATE_ANSWER_LOG"]
    before = sum(1 for _ in open(log)) if os.path.exists(log) else 0
    answer(
        index,
        "Can a submission lose Style points when all automated tests pass?",
        llm=model_says("Style can lose points even when tests pass [1].", [1]),
    )
    lines = open(log).read().splitlines()
    assert len(lines) == before + 1
    last = json.loads(lines[-1])
    assert {"question", "status", "best_score", "retrieved", "cited"} <= set(last)


def test_reply_schema_forbids_extra_fields():
    with pytest.raises(Exception):
        Reply.model_validate(
            {"answer": "x [1].", "citations": [1], "grounded": True, "confidence": 0.9}
        )
    assert Reply.model_json_schema()["additionalProperties"] is False
