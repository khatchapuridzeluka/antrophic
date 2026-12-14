# Confidence policy · Submission screenshot / diagram extraction

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

## 1 · Routes

| Route | What it means | What the instructor sees | What gets created |
|---|---|---|---|
| `accepted` | required fields present, evidenced, consistent | facts shown as read from the image | structured attachment summary |
| `confirm` | soft flags only | values highlighted with one question | draft summary until confirmed |
| `review` | one or more hard flags | hard fields **empty**, image beside them | draft in the review queue |
| `rejected` | not a submission screenshot/diagram | what it looked like, and to upload the right attachment | nothing |

## 2 · Signals, per required field (`kind`, `title`, `visible_text`, `relevance`)

| Field | Signal | Condition | Flag | Hard or soft |
|---|---|---|---|---|
| each required | value present | `value is None` | `missing` | hard |
| each required | evidence present | `evidence is None` | `no_evidence` | hard |
| each required | self-rated confidence | `confidence < 0.6` | `low_confidence` | soft |
| `kind` | format valid | not in allowed enum | `invalid_kind` | hard |
| `relevance` | format valid | not in allowed enum | `invalid_relevance` | hard |
| `relevance` | unrelated | value is `unrelated` | `unrelated` | hard |

Order: missing, then evidence, then confidence. Evidence before the model's number.

## 3 · From flags to a route

```
not looks_like_submission_image(x)   → rejected
any hard flag                        → review
any soft flag, no hard flag          → confirm
no flags                             → accepted
```

## 4 · The reason text

| Flag | On screen |
|---|---|
| `missing` | "[Field]: not found on the image" |
| `no_evidence` | "[Field]: we could not find the text this came from" |
| `low_confidence` | "[Field]: we think this is readable, but are not sure" |
| `invalid_kind` | "Kind: not a recognised attachment kind" |
| `unrelated` | "This image does not look related to the assignment rubric" |

## 5 · Tests (hand-written extractions, no API calls)

1. Clean extraction → `accepted`.
2. Degraded case (`visible_text` missing) → `review`, hard `{visible_text}`.
3. Low confidence only → `confirm`.
4. Quiet Hours / Wi-Fi notice → `rejected`.

## 6 · What we measure once it runs

- Share of images per route; target under 30% in review.
- Wrong accepts found by instructors become new tests.
- Thresholds revisited after twenty real images; change recorded in `docs/decisions/`.
