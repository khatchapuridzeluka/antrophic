# Design Review · GradeMate · team-grademate

Members: Luka Kalandadze · kalandadze · Repo keeper · Luka Khachapuridze · khatchapuridzeluka · Spec keeper / Feature lead · Davit Vacheishvili · Vache7722 · Eval keeper · Graded commit: tag `design-review`

## 1 · Problem, users, success criteria

**Problem.** Programming instructors who teach several groups spend hours per assignment collecting student work, unpacking whatever form it arrived in, running the code, checking it against the rubric, and writing feedback. AI chat helps one submission at a time; the steps around it stay manual, feedback drifts, and recurring mistakes are not tracked.

**Users.** University programming instructors grading 30 or more code submissions per assignment. First user: Vache (CS lecturer). Students are affected but never use the system. Full spec: `docs/spec.md`.

| # | Success criterion | Measured by | Today |
|---|---|---|---|
| S1 | Draft totals agree with instructor totals within ±1 on at least 8 of 10 reference rows | `evals/reference_scores.yaml` (planned) + live draft run | not yet measured; AC1–AC2 ingest green |
| S2 | Answers about the brief/rubric/policy cite a corpus document or refuse | `evals/golden.yaml` + `evals/results/` | offline run committed |
| S3 | Screenshot attachments are accepted only when required fields are evidenced; otherwise confirm/review/reject | `docs/confidence-policy.md`, `tests/test_checks.py` | passing |
| S4 | Median cost per graded submission under $0.02 | `logs/usage.jsonl` | see section 5 |

## 2 · Architecture and data flow

```mermaid
flowchart LR
  I[Instructor] -->|local / synthetic course| API[GradeMate]
  API --> F[list_submissions fetch]
  F --> U[ingest unpack .py only]
  U --> IMG[screenshot extract]
  IMG --> D{decide accept/confirm/review/reject}
  D -->|review| HQ[Instructor review]
  I -->|ask about rubric/policy| R[hybrid retrieve k=5]
  R --> IDX[(data/index)]
  R -->|score below threshold| REF[Refusal, no model call]
  R --> M1[gemini: grounded answer]
  M1 --> CC{check_citations}
  CC -->|fails| REF
  CC -->|passes| ANS[Answer + citations]
  CORPUS[(data/corpus)] --> ING[python -m src.index]
  ING --> IDX
  U --> LATER[later: runner + draft grade]
  LATER --> HQ
  HQ --> CSV[approved CSV export]
```

| Model call | Model id | Input | Output | Validated by |
|---|---|---|---|---|
| embed | `openai/text-embedding-3-small` (offline: trigram-hash) | chunks at ingest, question at query | unit vectors | index refuses mismatched model (`src/index.py`) |
| grounded answer | `google/gemini-3.8-flash` | prompt with numbered sources | `{answer, citations, grounded}` | pydantic `Reply`, then `check_citations()` |
| screenshot extraction | `google/gemini-3.8-flash` | downscaled image + schema | value/evidence/confidence per field | pydantic `Extraction`, then `decide()` |

The refusal arrow from retrieval is the cheapest safety feature: nothing is generated when nothing relevant was found. The instructor is always in the loop for grades (`docs/decisions/0002 instructor approves every grade.md`).

## 3 · Risks and safety threats

| Risk | What a user would see | Mitigation | Owner |
|---|---|---|---|
| Wrong draft grade hurts a student | incorrect total exported | instructor approval per row; no approve-all (`docs/spec.md` AC7) | Luka Khachapuridze |
| Prompt injection in student code | inflated score | code check flags `suspicious_content`; golden / HW1 gate keeps total (`hw1/kalandadze/`, policy corpus) | Luka Kalandadze |
| Torn / unreadable screenshot becomes "fact" | wrong failure attributed | Lab 3 confidence routing; hard fields never prefilled (`docs/confidence-policy.md`) | Luka Kalandadze |
| Invented answer about the rubric | feedback cites nothing real | grounded answers + citation check (`src/answer.py`); golden g1 | Davit Vacheishvili |
| Privacy leak (name/email in prompt) | personal data in logs | IDs only; synthetic fixtures (`docs/decisions/0001`) | Luka Kalandadze |
| Provider outage / price change | drafts fail or cost spikes | usage log; fallback chain planned Week 10 | Luka Kalandadze |

## 4 · Evaluation plan

- Golden set: `evals/golden.yaml`, 5 questions (2 factual, 1 reasoning, 1 edge, 1 refusal), threshold 0.70.
- Last run: offline stand-ins, `evals/results/2026-12-13-1148-offline-k5.json`: **5/5 (1.00)**. Live run with real models replaces this line when the team key is used.
- What failed and why: nothing on this offline run. An earlier offline pass without the strengthened suspicious-content wording failed g3; we fixed the corpus (not the golden question) and re-ran.
- By Week 11: 10 questions (3 factual, 2 reasoning, 2 edge, 2 refusal, 1 format), LLM judge from another family, CI gate blocking merges below 0.70.

## 5 · Token budget

| Feature | Model | Tokens in / out | Cost per request | Latency | Source |
|---|---|---|---|---|---|
| grounded `/ask` | gemini-3.8-flash + embed | ~1,500 / 150 (est.) | ~$0.002 | to measure live | prompt size; median from `logs/usage.jsonl` after live run |
| screenshot extract | gemini-3.8-flash | ~1,200 / 200 (est.) | under $0.005 | under 8 s target | `docs/multimodal-spec.md` |
| index corpus | text-embedding-3-small | once per rebuild | under $0.001 | seconds | ingest run |

Monthly at 240 submissions (spec napkin math) × ~$0.011 draft path ≈ **$2.64/month** for grading tokens, plus a few dollars for instructor Q&A over the corpus. Putting the whole corpus in every prompt would cost far more per question (`Lab-4/resources/rag-or-long-context.md` arithmetic).

## 6 · Team, roles and decisions

- Team contract: `TEAM-CONTRACT.md` · roles: `docs/TEAM-REPO.md` section 1
- Decision records: `docs/decisions/0001 synthetic student data.md` · `docs/decisions/0002 instructor approves every grade.md` · `docs/decisions/0003 only python source files are ingested.md` · `docs/decisions/0004-hybrid-retrieval.md` · `docs/decisions/0005-k-equals-5.md`
- Next: Week 5 wraps fetch/ingest/runner as tools (MCP). Spec keeper drives the first tool slice; eval keeper owns golden growth.
