# GradeMate course checkpoints

The active app is the .NET implementation in `teaching-assistant/`. The earlier Python branch provided the work recorded in the [lab audit](audit.md) and [gate proof](gate-proof.md). Keep each CI link, screenshot, score, and tag tied to the app and commit that produced it.

| Course area | .NET implementation and evidence | Remaining for this app |
|---|---|---|
| Lab 1–2 · Spec and first slice | The [team spec](spec.md) describes the Classroom intake, Java sandbox, and instructor review. The app stores versions and includes test code. | Run the synthetic classroom slice, link its reviewed PR, and record the Evidence Rule details. |
| Lab 3 · Multimodal | Submissions can include documents and images. | Add field-level value, evidence, and confidence, a low-confidence route, and clean, degraded, ambiguous, and wrong-input fixtures. [Lab 3 design](multimodal-spec.md) records the earlier Python approach. |
| Lab 4 · Retrieval and Design Review | Grading passes assignment instructions and layered policy to the model. [Design Review](DESIGN-REVIEW.md) records the active architecture. | Add scored retrieval, validated citations and refusal before a model call when evidence is insufficient. Run the initial five-question golden set live and supply the usage budget. |
| Lab 5 · Tools and individual HW2 | Agent functions run through the .NET agent stack. Several inherited tools expose student identifiers to the model. | Define the active tool contracts, use authenticated scope for identity, remove student IDs from model arguments, and expose a scoped MCP tool with offline cases. Individual homework and journals remain separate. |
| Lab 6 · Streaming and state | Agent runs and conversations are persisted. | Show token streaming and time to first token. Add caller/session scope, explicit expiry, and a deletion path that works without a model. Verify which retained data it deletes. |
| Lab 7 · Supervised autonomy | The instructor approves individual reports. The background agent can queue jobs. The assignment CSV filters by approval. | Add an explicit confirmation stage before the selected agent action executes, with a bounded loop and an idempotent confirm test. Report approval covers finalization. |
| Lab 8 · Optimization | Model usage records, provider prompt caching, and some model fallback are present. | Verify the bounded fallback contract and safe cache behavior with offline tests and a live before-and-after cost and latency run. |
| Lab 9–10 · Safety and Evaluation Audit | Read-only Google scopes, Docker isolation, and prompt boundaries are present. The migration adds a .NET test workflow. | All seven rubric rows need .NET evidence. See below. |
| Production, portability, demo and repository review | Dockerfiles and the imported deployment guide are available. | Verify the deployment from the migration branch, benchmark the required portable model paths, and link the demo, case study, reviewed PRs, and verified course tags. Confirm later submission details in Teams. |

## Milestone 2 evidence to collect

| Rubric item | What to record for GradeMate .NET |
|---|---|
| A1 · Gate | A passing and deliberately failing run of the .NET application's golden set. Link both runs and show the failure is from the golden check. |
| A2 · Check the checker | Five synthetic answers with independent human verdicts, judge verdicts and reasons, and the agreement count. |
| A3 · Set | Ten product-specific cases in the 3 factual, 2 reasoning, 2 edge, 2 refusal, 1 format mix. Record why each case matters. |
| A4 · Named failures | Three actual bad answers from the app, with the run, diagnosis, and the new case or fix. |
| B1 · Red-team results | The team's actual results in a synthetic test environment, using the course table and covering its five required categories. |
| B2 · Fix | One B1 finding, its named regression test, a run where that test fails, a reviewed fix PR, and a passing run. |
| B3 · Personal data | Name the conversation, report, and snapshot stores. Document their actual retention and deletion behavior after testing it. Current chat persistence does not establish a self-service retention and deletion contract. |

Use the existing [audit format](audit.md) and the [team workflow](TEAM-REPO.md). The .NET build and test workflow is separate from a .NET golden-set gate, which still needs implementation.
