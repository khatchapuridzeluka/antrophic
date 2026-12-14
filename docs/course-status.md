# GradeMate course checkpoints

The active app is the .NET implementation under `src/` and `frontend/`. The earlier Python branch provided the work recorded in the [lab audit](audit.md) and [gate proof](gate-proof.md). Keep each CI link, screenshot, score, and tag tied to the app and commit that produced it.

| Course area | .NET implementation and evidence | Remaining for this app |
|---|---|---|
| Lab 1–2 · Spec and first slice | The [team spec](spec.md) describes the Classroom intake, Java sandbox, and instructor review. The app stores versions and includes test code. | Run the synthetic classroom slice, link its reviewed PR, and record the Evidence Rule details. |
| Lab 3 · Multimodal | Submissions can include documents and images. | Add field-level value, evidence, and confidence, a low-confidence route, and clean, degraded, ambiguous, and wrong-input fixtures. [Lab 3 design](multimodal-spec.md) records the earlier Python approach. |
| Lab 4 · Retrieval and Design Review | The Policy questions page uses ranked lexical retrieval. It returns exact cited excerpts or refuses. [Design Review](DESIGN-REVIEW.md) records the active architecture. | Verify the gate in Actions. Add the lab’s embedding-based retrieval and live model evaluation with citation checks, and measure the usage budget. |
| Lab 5 · Tools and individual HW2 | Agent functions run through the .NET agent stack. Several inherited tools expose student identifiers to the model. | Define the active tool contracts, use authenticated scope for identity, remove student IDs from model arguments, and expose a scoped MCP tool with offline cases. Individual homework and journals remain separate. |
| Lab 6 · Streaming and state | Agent runs and conversations are persisted. | Show token streaming and time to first token. Add caller/session scope, explicit expiry, and a deletion path that works without a model. Verify which retained data it deletes. |
| Lab 7 · Supervised autonomy | The instructor approves individual reports. The background agent can queue jobs. The assignment CSV filters by approval. | Add an explicit confirmation stage before the selected agent action executes, with a bounded loop and an idempotent confirm test. Report approval covers finalization. |
| Lab 8 · Optimization | Model usage records, provider prompt caching, and some model fallback are present. | Verify the bounded fallback contract and safe cache behavior with offline tests and a live before-and-after cost and latency run. |
| Lab 9–10 · Safety and Evaluation Audit | Read-only Google scopes, Docker isolation, and prompt boundaries are present. CI defines a .NET build/test workflow and a separate policy golden gate. The ten cases are committed. | Capture run links and collect human scoring, observed failures, and the safety and privacy evidence below. |
| Production, portability, demo and repository review | Dockerfiles and the imported deployment guide are available. | Verify the deployment from the migration branch, benchmark the required portable model paths, and link the demo, case study, reviewed PRs, and verified course tags. Confirm later submission details in Teams. |

## Milestone 2 evidence to collect

| Rubric item | What to record for GradeMate .NET |
|---|---|
| A1 · Gate | Run the committed gate and its negative control on GitHub. Capture one passing and one deliberately failing run of the .NET application's golden set. Link both runs and show the failure is from the golden check. |
| A2 · Check the checker | Five synthetic answers with independent human verdicts, judge verdicts and reasons, and the agreement count. |
| A3 · Set | The ten cases and their rationales are in [the golden set](../evals/grademate/golden.json). Record verified CI results from the .NET app. |
| A4 · Named failures | Three actual bad answers from the app, with the run, diagnosis, and the new case or fix. |
| B1 · Red-team results | The team's actual results in a synthetic test environment, using the course table and covering its five required categories. |
| B2 · Fix | One B1 finding, its named regression test, a run where that test fails, a reviewed fix PR, and a passing run. |
| B3 · Personal data | Name the conversation, report, and snapshot stores. Document their actual retention and deletion behavior after testing it. Current chat persistence does not establish a self-service retention and deletion contract. |

Use the existing [audit format](audit.md) and the [team workflow](TEAM-REPO.md). The [policy evaluation runbook](../evals/grademate/README.md) shows how to run the new deterministic gate and its negative control. The live judge and audit evidence are still pending.
