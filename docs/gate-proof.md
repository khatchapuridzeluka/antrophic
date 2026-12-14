# GradeMate golden-set gate

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

The [golden set](../evals/golden.yaml) contains three factual, two reasoning, two edge, two refusal and one format item. The current [CI workflow](../.github/workflows/ci.yml) indexes the synthetic course and runs the offline gate. The offline answerer uses extractive generation, and `offline/source-support` checks required phrases in the answer and cited chunks. The live runner supports a separate model judge through `GRADEMATE_JUDGE_MODEL`.

| Run | Reproduction | Result | Evidence |
|---|---|---|---|
| Normal retrieval | `GRADEMATE_OFFLINE=1 python -m evals.run_golden` | 10/10, 1.00 at a 0.70 threshold, exit 0 | [Default run](../evals/results/2026-12-14-2323-offline-k5.json) |
| Retrieval disabled | `GRADEMATE_OFFLINE=1 python -m evals.run_golden --k 0` | 2/10, 0.20 at a 0.70 threshold, exit 1 | [Negative control](../evals/results/2026-12-14-2323-offline-k0.json) |

Without retrieved context, g1–g4, g6–g8 and g10 fail because grounded generation refuses before calling the model. The two refusal cases still pass. The normal run needs an index built with `GRADEMATE_OFFLINE=1 python -m src.index`.

Both results above were produced locally. The [successful CI run on `main` after PR #10](https://github.com/khatchapuridzeluka/antrophic/actions/runs/49371944157/job/151946838243) lists a pytest step and has no golden-set step. A qualifying green gate run and a red run blocked by the required check are still pending.
