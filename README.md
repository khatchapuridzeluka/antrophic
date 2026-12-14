# GradeMate

**An AI grading assistant that helps university programming instructors grade code submissions: it fetches, unpacks and tests each one, then drafts rubric-based grades and feedback for the instructor to approve.**
CS6920 capstone · Fall 2026 · GradeMate · Luka Kalandadze, Luka Khachapuridze, Davit Vacheishvili

> Status: GradeMate has local intake, screenshot extraction, grounded rubric Q&A, supervised intake and scoped session memory. See the [course checklist](docs/course-status.md) for submission status and the [audit](docs/audit.md) for evidence.

## The problem
Programming instructors spend hours per assignment downloading each student's zip, unpacking it, running the code, checking it against the rubric and writing feedback. Even when they use an AI chat to help, every step around it is manual, results are inconsistent, and nobody tracks each student's recurring mistakes.

## Demo
Coming later: 2-minute narrated video (YouTube Unlisted) · backup demo video (Week 14) · deployed URL (from Week 12)

## Run it
```
cp .env.example .env        # then fill in your own values
pip install -r requirements.txt
GRADEMATE_OFFLINE=1 pytest -q tests
GRADEMATE_OFFLINE=1 python -m src.index
GRADEMATE_OFFLINE=1 python -m evals.run_golden
```
Start the API with `uvicorn src.app:app --reload`. The [intake contract](docs/agent-contract.md) and [state contract](docs/state-contract.md) describe the authenticated routes. All development uses synthetic course data.

## How it works
Pipeline today: local/synthetic course (fetch submissions) → unpack zips to `.py` only → (Lab 3) extract facts from submission screenshots with a low-confidence path → (Lab 4) answer instructor questions from rubric/brief/policy with citations or refuse → later: sandboxed tests, draft grades via `src/llm.py`, instructor approval, CSV export.
Architecture: see `docs/DESIGN-REVIEW.md`. Key decisions: [docs/decisions/](docs/decisions/)

## Does it work? (evidence)
| What we measure | Result | Where |
|---|---|---|
| Unit tests | Offline suite | `GRADEMATE_OFFLINE=1 pytest -q` |
| Golden set | 10/10 offline at k=5 | [Gate proof](docs/gate-proof.md) |
| Cost per graded submission | target < $0.02 | `logs/usage.jsonl` |
| p95 latency per submission | target < 30 s | `logs/usage.jsonl` |

## Case study
Coming in Week 13: docs/case-study.md (what we built, what we delegated, what we measured, what we would change).

## Team and how we work
Luka Kalandadze (repo keeper) · Luka Khachapuridze (spec keeper / feature lead) · Davit Vacheishvili (eval keeper)
Team rules: [docs/TEAM-REPO.md](docs/TEAM-REPO.md) · Spec: [docs/spec.md](docs/spec.md) · Delegation log: [docs/delegation-log.md](docs/delegation-log.md) · Journals: [docs/journal/](docs/journal/) · Team contract: [TEAM-CONTRACT.md](TEAM-CONTRACT.md)
