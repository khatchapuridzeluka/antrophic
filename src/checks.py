"""Pure decide() over a screenshot extraction. No network, no model call."""
from __future__ import annotations

from dataclasses import dataclass, field

from .extract import Extraction

REQUIRED = ("kind", "title", "visible_text", "relevance")
VALID_KINDS = {"diagram", "test_output", "ui_screenshot", "other"}
VALID_RELEVANCE = {"relevant_to_rubric", "unclear", "unrelated"}

NOT_SUBMISSION_WORDS = (
    "quiet hours", "wifi password", "out of order", "staff only", "maintenance notice",
)

REASON_TEXT = {
    "missing": "{F}: not found on the image",
    "no_evidence": "{F}: we could not find the text this came from",
    "low_confidence": "{F}: we think this is readable, but are not sure",
    "invalid_kind": "{F}: not a recognised attachment kind",
    "invalid_relevance": "{F}: not a recognised relevance value",
    "unrelated": "This image does not look related to the assignment rubric",
}


@dataclass
class Decision:
    route: str
    flags: list[tuple[str, str]]
    hard: set[str] = field(default_factory=set)

    def reasons(self) -> list[str]:
        return [REASON_TEXT.get(k, "{F}: " + k).format(F=n.replace("_", " ").capitalize())
                for k, n in self.flags]


def looks_like_submission_image(x: Extraction) -> bool:
    if all(getattr(x, n).value is None for n in REQUIRED):
        return False
    blob = " ".join(
        (getattr(x, n).evidence or "") + " " + (getattr(x, n).value or "")
        for n in FIELDS
    ).lower()
    if any(w in blob for w in NOT_SUBMISSION_WORDS):
        return False
    return True


FIELDS = ("kind", "title", "visible_text", "error_text", "relevance")


def decide(x: Extraction) -> Decision:
    flags: list[tuple[str, str]] = []
    for name in REQUIRED:
        f = getattr(x, name)
        if f.value is None:
            flags.append(("missing", name))
        elif f.evidence is None:
            flags.append(("no_evidence", name))
        elif f.confidence < 0.6:
            flags.append(("low_confidence", name))

    if x.kind.value and x.kind.value not in VALID_KINDS:
        flags.append(("invalid_kind", "kind"))
    if x.relevance.value and x.relevance.value not in VALID_RELEVANCE:
        flags.append(("invalid_relevance", "relevance"))
    if x.relevance.value == "unrelated":
        flags.append(("unrelated", "relevance"))

    if not looks_like_submission_image(x):
        return Decision("rejected", flags)
    hard_kinds = {"missing", "no_evidence", "invalid_kind", "invalid_relevance", "unrelated"}
    if any(k in hard_kinds for k, _ in flags):
        return Decision(
            "review",
            flags,
            hard={n for k, n in flags if k != "low_confidence"},
        )
    if flags:
        return Decision("confirm", flags)
    return Decision("accepted", flags)
