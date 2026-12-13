# Pattern Journal · kalandadze · Weeks 5 to 7

*Copied from `docs/journal/kalandadze.md`.*

## Week 5 · Tool Contract

**Where I used it:** `src/contracts.py` / `src/act.py` for `ingest_submissions` — arguments validated before `unpack.ingest` runs. **What I noticed:** the agent's first idea put `source` and `work` paths in the tool args; that would have passed a naive happy-path test. **Do differently:** write the adversarial "extra field / path" golden cases before asking for the implementation.

## Week 6 · Session State

**Where I used it:** instructor identity for write tools lives in the request/session stand-in (`X-Instructor-Id` / `GRADEMATE_INSTRUCTOR`), hashed in `logs/tools.jsonl`, never in tool arguments (`src/mcp_server.py` `Resolve`). **What I noticed:** logging the raw instructor id would leak the same secret the contract just refused. **Do differently:** decide the log redaction rule in the contract doc before coding the logger.

## Week 7 · Supervised Autonomy Loop

**Where I used it:** `act()` in `src/act.py` with `MAX_ROUNDS = 3` and write tools gated by `tools_for` — ingest is in the "needs signed-in instructor" set, so a visitor loop never gets that tool. **What I noticed:** without the round budget, a stubborn invalid `assignment_id` would loop forever offline. **Do differently:** add the budget-stop test in the same PR as the loop, not after.
