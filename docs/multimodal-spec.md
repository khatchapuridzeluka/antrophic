# Multimodal spec · Submission screenshot / diagram extraction

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

## 1 · The input

- **What the user has in their hand:** a screenshot of failing tests, a flowchart, or a UI capture attached to a programming submission.
- **How it reaches us:** uploaded as an image attachment next to the student's source (phone photo or IDE screenshot).
- **Typical quality:** IDE fonts, occasional blur, cropped windows; about one in ten is partly unreadable.
- **What we will never accept:** faces, ID documents, or photos with another person's personal data.

## 2 · The fields

| Field | Type after normalisation | Required | Normalisation rule | Example value | Example evidence |
|---|---|---|---|---|---|
| `kind` | enum | yes | one of `diagram`, `test_output`, `ui_screenshot`, `other` | `test_output` | `FAILED tests/test_add.py` |
| `title` | string | yes | trim, collapse whitespace | `pytest output` | `===== FAILURES =====` |
| `visible_text` | string | yes | key readable text, capped ~200 chars | `AssertionError: assert 3 == 4` | `AssertionError: assert 3 == 4` |
| `error_text` | string | no | exact error line if present | `AssertionError` | `AssertionError` |
| `relevance` | enum | yes | `relevant_to_rubric`, `unclear`, or `unrelated` | `relevant_to_rubric` | `FAILED tests/test_add.py` |

Every field returns `value`, `evidence`, `confidence`. `null` when unreadable. A guess is never a value.

## 3 · The schema

```python
class Field(BaseModel):
    value: str | None
    evidence: str | None
    confidence: float = PField(ge=0.0, le=1.0)

class Extraction(BaseModel):
    kind: Field
    title: Field
    visible_text: Field
    error_text: Field
    relevance: Field
```

## 4 · Acceptance criteria

1. Given `tests/images/clean.jpg`, every required field has a non-null value with non-null evidence, and the result validates.
2. Given `tests/images/degraded.jpg`, `visible_text` is `null` or the route is `confirm` / `review`; it is never `accepted`.
3. Given `tests/images/not-applicable.jpg`, the route is `rejected` and nothing is created for the grader queue as a fact.
4. One call at 1024 px costs under $0.005 and returns in under 8 seconds (from `logs/usage.jsonl`).
5. `decide()` makes no network call and its tests run with no API key.

## 5 · Test images (in `tests/images/`)

| File | What it is | What we expect |
|---|---|---|
| `clean.jpg` | crisp pytest failure screenshot | accepted |
| `degraded.jpg` | same, bottom half blurred / unreadable | review or confirm |
| `ambiguous.jpg` | diagram with unclear labels | confirm |
| `not-applicable.jpg` | Quiet Hours / Wi-Fi notice | rejected |

## 6 · Model and budget

- Model: `google/gemini-3.8-flash` via OpenRouter (`GRADEMATE_MODEL`).
- Approximate cost per image at 1024 px: under $0.005.
- Expected volume: tens of screenshots per assignment × a few assignments/month.

## 7 · Out of scope for this slice

- Multi-page PDFs, handwriting OCR, grading from the image alone without source code.

## 8 · Stretch

- Run twice and flag disagreeing fields (`disagreements()`).
