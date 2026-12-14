from types import SimpleNamespace

import pytest

from evals.judge import judge
from evals.run_golden import score


@pytest.mark.parametrize(("sources", "answer", "required", "expected"), [
    ("Late work is allowed for 48 hours.", "48 hours [1].", ["48"], 1.0),
    ("Late work is allowed for 48 hours.", "72 hours [1].", ["48"], 0.0),
    ("Late work is allowed for 24 hours.", "48 hours [1].", ["48"], 0.0),
    ("48 hours", "", ["48"], 0.0),
    ("", "48 hours [1].", ["48"], 0.0),
])
def test_offline_source_support(sources, answer, required, expected):
    result, reason = judge("How long is work accepted?", sources, answer, required)
    assert result == expected
    assert reason


def test_format_check_requires_the_citation_on_the_numeric_claim():
    item = {"expect": "answered", "must_match": r"\b48 hours\b[^.!?]*\[\d+\]"}
    response = SimpleNamespace(status="answered", text="48 hours. See the brief [1].", sources=[])
    assert score(item, response) == (False, ["answer did not match its required format"])
