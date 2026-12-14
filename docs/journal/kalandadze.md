# Pattern Journal · Luka Kalandadze

*One entry per teaching week, 2 to 3 sentences. Graded inside HW1 (W1-4), HW2 (W5-7), and the Repository Review (W10-14). Honest beats polished.*

Format per entry:
**W# · [Pattern name]** · Where I applied it · What I delegated to AI · How I verified it

---

**W1 · Context as Budget** · Applied in GradeMate's context list: the model sees the brief, the rubric, source capped at about 6,000 tokens, and a student id. Names, emails, binaries, `node_modules`, and `.venv` stay out. I delegated a first draft of that list; it wanted the whole submission archive and the classroom record in the prompt. We rejected both, because the grade does not need them and a name in the prompt is a privacy leak. Verified by checking every acceptance criterion against the list: nothing the model must do depends on a field we cut. Next time I would count tokens on one fixture file before writing 7,000 into the napkin math.

**W2 · Spec Before Code** ·I applied it in `docs/spec.md`, where I delegated listing the three biggest ambiguities and rewriting GradeMate's success criteria so each one is measurable. I rejected the proposal to replace the 15-minute live-run bound with a p95 latency check in CI, because those tests must not call the model and would not measure a 30-submission run. I kept the wall-clock record in `evals/results/` and checked that each of the four criteria names an input, a threshold, and where the number is read.

**W3 · Uncertainty-Aware UX** · Applied in the grade draft, not in a confidence number the model gives itself. A truncated submission or a grade JSON that fails `schemas/grade.json` is `needs_manual_grading`, and the total is left empty instead of prefilled. I delegated the policy wording; the draft treated a successful model call as an acceptable grade. That fails the lab: empty or cut-off input goes to a person, and `decide()` must be a pure function with no model call inside. Verified by reading AC4 and checking the row a human sees is blank on those cases. Next time I would write the four routes (accept, confirm, review, reject) in `docs/confidence-policy.md` before asking an agent to implement `decide()`.

**W4 · Grounded Generation** · Applied in GradeMate's corpus Q&A: answers about the brief, rubric and policy must cite a retrieved chunk or refuse, and `check_citations()` turns a bad `[n]` into a refusal. I delegated the Lab 4 slice (chunk/index/hybrid retrieve/answer + golden set); the first draft still used CampusPulse env names and would have weakened a failing golden item. We kept `GRADEMATE_*`, committed the offline result, and recorded k=5 in decision 0005. Verified with `GRADEMATE_OFFLINE=1 pytest -q tests` and `python -m evals.run_golden`. Next time I would write `evals/golden.yaml` before wiring retrieve, so a failing question gets fixed instead of deleted.

**W5 · Tool Contract** · Applied in `ingest_submissions`: `extra="forbid"` and `assignment_id` pattern run in `call_tool` before any unpack. I delegated the first tool sketch; it put filesystem paths in the arguments. Rejected. Verified with `tests/test_act.py` and `evals/tools/kalandadze.yaml` adversarial case i5. Next time I would write the golden yaml before the tool body.

**W6 · Session State** · Applied by keeping instructor identity in the header/env and hashing it in `logs/tools.jsonl`. I delegated the MCP wiring; the first draft logged the raw instructor string. Rejected. Verified by `test_every_call_writes_one_log_line_without_the_instructor_id`. Next time I would name the log fields in the contract table first.

**W7 · Supervised Autonomy Loop** · Applied in `act()` with a three-round budget and write tools withheld from visitors. I delegated the loop; it originally retried forever on bad args in the offline stub. Verified by `test_loop_stops_after_the_budget` and `test_visitor_asking_to_ingest_is_told_to_sign_in`. Next time I would list which tools need a yes (sign-in) in `docs/tool-contracts.md` before coding `tools_for`.
