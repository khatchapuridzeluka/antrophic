# Delegation log · GradeMate

*One entry per significant delegation to an AI agent: what we asked, what came back wrong, how we caught it.*

---

## #1 · First slice: list and ingest (AC1, AC2) · slice-1-fetch-unpack

**Driver:** Luka Khachapuridze · **Reviewer:** Luka Kalandadze · **Agent:** Claude Code (Opus 5.5)

**What we asked.** "Implement the First slice in docs/spec.md (AC1, AC2) using a fake course in tests/fixtures/. Propose a plan first. Do not write any files until I approve the plan."

**Gate 1 · plan.** The agent pointed out that the spec's First slice said AC4 + AC2, not AC1 + AC2. We chose AC1 + AC2 and updated that line in the same PR. The approved plan used an 8-student synthetic course including a corrupt zip, an empty submission, one with no source files, a zip with a `../` entry, and a missing student.

**What came back wrong.**
- The first zip path check, `_safe_member`, mixed `or` with a conditional expression in one line, so it was unclear which part the `if` applied to. The agent rewrote it as two plain checks before the first test run.
- Gate 2 review found more:
  - The zips existed only inside `tests/conftest.py`, so the committed course and the tests disagreed. In a demo, s03 (`LATE`, 0 attachments) came out `empty` and s08 came out `empty`, while the tests said `ok` and `unsafe_archive`.
  - The issue asked for `src/fetch.py` and `src/unpack.py`, but the agent created a single `src/submissions.py`.
  - The `.py`-only rule was new and written down nowhere.
  - The agent's own explanation linked the slice to the HW1 folders, which team code must not do.
- Fixes:
  - The zips, `node_modules/` and image files are now committed, and `tests/fixtures/course/README.md` lists every case.
  - The code is split into `fetch.py` and `unpack.py`.
  - Decision 0003, spec AC2 and `AGENTS.md` now state the `.py`-only rule.
  - `AGENTS.md` forbids imports from `hw1/` and `hw2/`.
  - The fake assignment is renamed `a01`.
- One review point was not a code bug: the demo wrote to a temporary folder passed in by hand, while the default really is `data/work/`. A test now pins that default.

**How we verified.**
- `pytest -q tests`: 22 passed.
- Three mutation checks showed the tests can fail:
  - Removing the `..` check failed 2 s08 tests.
  - Emptying the skip-folder list failed the folder test.
  - Changing the default to `work` failed the new default-folder test.
- With the code restored, all 22 passed.
- A demo `ingest` on the committed course gives the same 8 results as the tests, and no `escape.py` was written anywhere.
- Driver's own Gate 2 run, in PowerShell on Windows: `pytest -q tests` gave `22 passed in 0.83s`.

---

## #2 · Lab 3 multimodal: screenshot extract + decide · slice-lab3-multimodal

**Driver:** Luka Kalandadze · **Reviewer:** (pending teammate) · **Agent:** Cursor Composer

**What we asked.** Implement Lab 3 for GradeMate: multimodal spec and confidence policy for submission screenshots/diagrams; `src/extract.py`, pure `decide()` in `src/checks.py`, downscale, `src/llm.py` with logging; four synthetic test images; offline unit tests for `decide()`.

**What came back wrong / what we fixed by hand.**
- First pass risked putting a model call inside `decide()`; kept `decide()` pure with enum and evidence checks only.
- Quiet Hours / Wi-Fi notice must reject via content words, not only via `relevance=unrelated`.
- Images are synthetic JPEGs generated with Pillow (no faces, no personal data).

**How we verified.** `GRADEMATE_OFFLINE=1 pytest -q tests/test_checks.py tests/test_images_downscale.py`

---

## #3 · Lab 4 RAG + golden set · slice-lab4-rag

**Driver:** Luka Kalandadze · **Reviewer:** (pending teammate) · **Agent:** Cursor Composer

**What we asked.** Implement Lab 4: retrieval spec, corpus under `data/corpus/`, chunk/index/retrieve/answer with citation checks and refusal, offline embed stand-in, `evals/golden.yaml` + `evals/run_golden.py`, Design Review draft, decisions 0004/0005.

**What came back wrong / what we fixed by hand.**
- Env vars renamed from CampusPulse defaults to `GRADEMATE_*`.
- `complete_json` must accept optional `image` so Lab 3 and Lab 4 share one `llm.py`.
- Golden set composition fixed to 2 factual / 1 reasoning / 1 edge / 1 refusal about GradeMate sources only.

**How we verified.** Offline index build + `python -m evals.run_golden` and `pytest -q tests`.

---

## #4 · Lab 5 tools + HW2 ingest_submissions · slice-hw2-kalandadze

**Driver:** Luka Kalandadze · **Reviewer:** (pending teammate) · **Agent:** Cursor Composer

**What we asked.** Build Lab 5 tool infra (contracts, call_tool, MCP, golden runner) and wrap `unpack.ingest` as HW2 tool `ingest_submissions` with five golden cases including adversarial identity injection.

**What came back wrong.** First sketch exposed `source`/`work` paths as tool arguments. Replaced with server env roots and `assignment_id` only. Instructor identity attempted as an argument in an early schema — removed; `Resolve` / header only.

**How we verified.** `GRADEMATE_OFFLINE=1 pytest -q tests` including `tests/test_tool_golden.py` and `tests/test_mcp.py`.

---

## Course catch-up · December 14, 2026

**Delegated to Codex.** Compared the course briefs against the checked-out branches, added explicit session memory, structured model streaming and supervised intake, wired model fallback into grounded Q&A, and recorded offline gate evidence in the audit.

**Verification.** Offline tests cover session scope, expiry and deletion, write confirmation and its four-step limit, provider fallback, and the source-support judge. The default golden run passed 10/10. Disabling retrieval produced 2/10 and exit status 1. Teammate review and live provider measurements are pending.

---

## .NET GradeMate migration · December 15, 2026

**Requested by** Luka Kalandadze

**Agent** Codex

**Teammate review** Pending

The request was to make the imported application the active GradeMate product and align the spec and course documents. Luka approved the new backend and frontend test workflow separately. The migration integrates the earlier coursework on a local branch, changes the product-facing labels, and adds assignment CSV export using instructor-approved reports.

The regression case `AssignmentCsv_ExportsOnlyTheLatestApprovedReportPerStudent` covers the 10-approved/20-in-review fixture, batches from other assignments and courses, and duplicate approvals. The controller records an export event without student identifiers. The earlier Python suite passed 88 tests. .NET verification is pending because the SDK was unavailable in the shell. Frontend verification is pending because npm could not fetch a missing dependency. Course deliverables without evidence are listed in the [course checklist](course-status.md).

---

## Root layout and policy gate · December 15, 2026

**Requested by** Luka Kalandadze

**Agent** Codex

The import was already on GitHub main. The follow-up branch incorporates the verified main commit, moves the application into the course layout, renames the projects, and adds the policy question service and its synthetic CI gate. It preserves the earlier Python tests and audit evidence.

The Python suite passed all 88 tests. An independent fixture check of the retrieval rule returned 10/10 for normal retrieval and 2/10 for disabled retrieval. This check did not execute the .NET assembly. The .NET SDK was unavailable, Docker socket access was denied, and the npm registry could not be reached in the working environment. Teammate review, actual CI evidence, and the live model and safety exercises are pending.
