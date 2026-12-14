# HW2 · Tool contract · `ingest_submissions` · kalandadze

**Tool:** `ingest_submissions` · **Owner:** kalandadze · **Team repo:** https://github.com/khatchapuridzeluka/antrophic  
**Code on `main` (after merge):** `IngestSubmissions` in `src/contracts.py` · `ingest_submissions` in `src/tools.py` · registry in `src/tools.py` · MCP in `src/mcp_server.py`  
**Product pull request:** see the open PR for `slice-hw2-kalandadze` · golden cases `evals/tools/kalandadze.yaml`

**In one sentence, for the model:** Unpack every submission for one assignment into the work folder (.py only). Adds files; never deletes the source drop.

| | |
|---|---|
| **Effect** | adds files under `GRADEMATE_WORK_DIR` only |
| **Undo** | delete `data/work/<assignment_id>/` |
| **Idempotent?** | second identical call returns the same summary shape (`total`/`ok`/`unreadable`/`missing`) |
| **Offered to** | signed-in instructor only (`tools_for` in `src/tools.py`) |
| **Identity from** | `Resolve(signed_in_instructor)` / `X-Instructor-Id`; never an argument |
| **Touches** | synthetic course drop (read) and work folder (write) |
| **Must never** | accept a path or instructor id from the model, or modify the source drop |

**Inputs**

| Argument | Type | Constraint | Description the model reads |
|---|---|---|---|
| `assignment_id` | string | pattern `^a[0-9]{2}$`; `extra="forbid"` | Assignment id, like a01 |

**Result.** `assignment_id`, `total`, `ok`, `unreadable`, `missing`, `reason_counts`.

**Expected failures**

| When | Message the model reads |
|---|---|
| unknown assignment | There is no assignment a99 in the course drop. Call list_submissions first with a known id like a01. |
| visitor | no tool named 'ingest_submissions' is available |
| extra identity field | invalid arguments: … instructor … Extra inputs are not permitted |

**The decision I had to make.** The first sketch took `source` and `work` paths as tool arguments so the model could "point at a folder". That is a path-injection hole. The final tool takes only `assignment_id`; roots come from server env. Removal is visible in `src/contracts.py` (`IngestSubmissions` has one field) and adversarial case `i5` in `evals/tools/kalandadze.yaml`.

**Where the five cases live.** `evals/tools/kalandadze.yaml`, run in CI by `tests/test_tool_golden.py`. Results: `evidence.md`.

**Log line.** Tool, arguments, ok/error, hashed instructor, latency in `logs/tools.jsonl`. Raw instructor id is never logged.
