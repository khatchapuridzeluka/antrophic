"""Submission screenshot / diagram → structured fields for the grader.

The model reads; decide() in checks.py chooses the route. Never guess a value.
"""
from __future__ import annotations

from pydantic import BaseModel
from pydantic import Field as PField

from .images import downscale
from .llm import complete_json


class Field(BaseModel):
    value: str | None
    evidence: str | None
    confidence: float = PField(ge=0.0, le=1.0)


class Extraction(BaseModel):
    kind: Field          # diagram | test_output | ui_screenshot | other
    title: Field
    visible_text: Field
    error_text: Field
    relevance: Field     # relevant_to_rubric | unclear | unrelated


FIELDS = ("kind", "title", "visible_text", "error_text", "relevance")

PROMPT = (
    "Read this image from a student programming submission. "
    "For every field return value, evidence (exact text you read) and confidence. "
    "kind must be one of: diagram, test_output, ui_screenshot, other. "
    "relevance must be one of: relevant_to_rubric, unclear, unrelated. "
    "If you cannot read a field, set value and evidence to null. Never guess."
)


def extract(image_bytes: bytes) -> Extraction:
    img = downscale(image_bytes)
    raw = complete_json(PROMPT, image=img, schema=Extraction.model_json_schema())
    return Extraction.model_validate(raw)


def disagreements(a: Extraction, b: Extraction) -> list[str]:
    return [n for n in FIELDS if getattr(a, n).value != getattr(b, n).value]
