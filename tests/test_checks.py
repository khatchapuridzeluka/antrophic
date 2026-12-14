"""Offline tests for screenshot decide() — no API calls."""
from src.checks import decide
from src.extract import Extraction, Field


def f(value, evidence="ev", confidence=0.9):
    return Field(value=value, evidence=evidence, confidence=confidence)


def clean():
    return Extraction(
        kind=f("test_output", "FAILED tests/test_add.py"),
        title=f("pytest output", "===== FAILURES ====="),
        visible_text=f("AssertionError: assert 3 == 4", "AssertionError: assert 3 == 4"),
        error_text=f("AssertionError", "AssertionError"),
        relevance=f("relevant_to_rubric", "FAILED tests/test_add.py"),
    )


def test_clean_extraction_is_accepted():
    d = decide(clean())
    assert d.route == "accepted"
    assert d.flags == []
    assert d.hard == set()


def test_missing_visible_text_goes_to_review():
    x = clean()
    x.visible_text = Field(value=None, evidence=None, confidence=0.0)
    d = decide(x)
    assert d.route == "review"
    assert "visible_text" in d.hard
    assert ("missing", "visible_text") in d.flags


def test_invented_value_without_evidence_is_hard():
    x = clean()
    x.visible_text = Field(value="AssertionError", evidence=None, confidence=0.99)
    d = decide(x)
    assert d.route == "review"
    assert ("no_evidence", "visible_text") in d.flags
    assert "visible_text" in d.hard


def test_low_confidence_only_is_confirm():
    x = clean()
    x.title = Field(value="pytest output", evidence="===== FAILURES =====", confidence=0.4)
    d = decide(x)
    assert d.route == "confirm"
    assert ("low_confidence", "title") in d.flags
    assert d.hard == set()


def test_quiet_hours_notice_is_rejected():
    x = Extraction(
        kind=f("other", "NOTICE"),
        title=f("Quiet Hours", "Quiet Hours"),
        visible_text=f("wifi password on the desk", "wifi password on the desk"),
        error_text=Field(value=None, evidence=None, confidence=0.0),
        relevance=f("unrelated", "NOTICE"),
    )
    d = decide(x)
    assert d.route == "rejected"


def test_unrelated_relevance_is_review_when_otherwise_valid():
    x = clean()
    x.relevance = f("unrelated", "staff only corridor")
    # looks_like_submission_image may still be true; unrelated is a hard flag
    d = decide(x)
    assert d.route in {"review", "rejected"}
    if d.route == "review":
        assert ("unrelated", "relevance") in d.flags
