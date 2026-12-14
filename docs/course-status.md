# Course deliverables · December 14, 2026

This inventory compares `AIPSD-F26` with the GradeMate working branch and GitHub's `main`. The semester overview and the lab folders use different lab numbering in places. The references below use the folder names.

| Requirement | Current state | Remaining evidence or work |
|---|---|---|
| HW1 / Milestone 1 (`Lab-3`) | All three HW1 folders and all five file groups are on `main`. | Each member's Teams form is outside the repository. |
| Design Review (`Lab-4`) | [Design review draft](DESIGN-REVIEW.md) covers the six rubric sections and the catch-up branch merged via [PR #9](https://github.com/khatchapuridzeluka/antrophic/pull/9). | Submission proof and live usage measurements for the budget section. |
| HW2 (`Lab-5` to `Lab-8`) | Kalandadze's branch merged via [PR #10](https://github.com/khatchapuridzeluka/antrophic/pull/10). | Khatchapuridzeluka and Vache7722 still need distinct tools and individual write-ups and journals. The homework brief calls for separate product and write-up PRs, red and green CI evidence, and individual forms. |
| Streaming and session state (`Lab-6`) | [State contract](state-contract.md), structured model streaming, verified-answer SSE, scoped expiring memory, deletion and offline tests. | Live-provider time-to-first-token evidence, a walkthrough, merge and tag. |
| Supervised autonomy (`Lab-7`) | [Assignment intake plan](agent-contract.md), confirmation routes and offline tests are implemented. | Live walkthrough, merge, tag and each member's journal entry. |
| Optimization (`Lab-8`) | [Fallback routing](fallback-plan.md) is wired into grounded Q&A and tested offline. | Live latency and cost measurements, merge and tag. Caching is disabled for potentially sensitive prompts. |
| Safety and Evaluation Audit / Milestone 2 (`W9/Lab-9`, `Lab-10`) | [Audit](audit.md), [gate proof](gate-proof.md), ten cases, a judge and offline evidence are available locally. | GitHub Actions evidence, independent scoring of live answers, team safety exercise, and a reviewed PR to `main`. The submission form calls for one submission per team with every teammate listed. |
| Production, portability, Demo Day, Repository Review | The Python README has placeholders for deployment, videos and the case study. | Production deployment evidence and the final deliverables listed in the semester README. The corresponding later lab briefs are absent from this course checkout. |

The GradeMate product spec also calls for an isolated Python test runner, integrated rubric grader, per-row approval and approved CSV export, plus score agreement, throughput and cost measurements. HW1 prototypes demonstrate portions of this workflow. GradeMate's shared application does not yet run that end-to-end flow.

The existing local tags are `lab1-spec` and `lab2-agentic`. Audit the course's required tags against approved commits before creating release tags on `main`.
