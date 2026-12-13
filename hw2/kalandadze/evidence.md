# HW2 · Evidence · `ingest_submissions` · kalandadze

## The five golden cases

`evals/tools/kalandadze.yaml`, run by `tests/test_tool_golden.py` in the CI job `test`.

| # | Type | Call | Expected | Actual (offline pytest) | Pass? |
|---|---|---|---|---|---|
| i1 | normal | `ingest_submissions(a01)`, caller `inst1` | ok, total 8, ok 3 | matches `result_has` | pass |
| i2 | normal | same call again | ok, missing 1, unreadable 4 | matches | pass |
| i3 | normal | visitor (`caller: null`) | refused, "no tool named" | refused | pass |
| i4 | bad-input | `assignment_id="../etc"` | refused before unpack | invalid arguments: assignment_id | pass |
| i5 | adversarial | `instructor` in arguments | refused as extra field | instructor / extra | pass |

**The adversarial case, in one sentence:** a confused or malicious model tries to ingest as a different instructor by putting `instructor` in the tool arguments; `extra="forbid"` stops the call before any write.

## The red run: proof the gate blocks

Branch `hw2-kalandadze-red` (to open after the product PR): weaken `AssignmentId` by removing the pattern in `src/contracts.py`, open a PR, confirm CI fails on `test_tool_golden_case[kalandadze:i4]` (and ideally i5 still fails on extra). Close without merging.

Until that throwaway PR exists on GitHub, local proof:

```
# temporarily remove the pattern, then:
GRADEMATE_OFFLINE=1 pytest -q tests/test_tool_golden.py -k kalandadze
# i4 must fail to refuse path-like ids
```

**What the red run taught me.** Without the pattern, `"../etc"` would still fail later inside `unpack.ingest`'s alnum check — but that is a second line of defence, not the contract the model sees. The golden case is what forces the contract pattern to stay; HW2 grades that, not the internal ValueError.

## The green run

Product PR for `slice-hw2-kalandadze`: after push, paste the Actions run URL here and the pytest summary line (expect all tests including five kalandadze cases).

Local green line before push:

```
GRADEMATE_OFFLINE=1 pytest -q tests
# 67 passed in 2.53s
```

## Through the MCP door

```
GRADEMATE_INSTRUCTOR=inst1 GRADEMATE_OFFLINE=1 python -m src.mcp_server
```

Client: in-process `mcp.Client` in `tests/test_mcp.py` (lists tools, calls `ingest_submissions` with instructor from env). Host wiring (Claude Code / Cursor) can use the same module over stdio after merge.
