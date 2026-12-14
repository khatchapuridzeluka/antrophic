# GradeMate Design Review · .NET migration draft

Team roles and reviewers are listed in the [team contract](../TEAM-CONTRACT.md). This draft describes the active app and identifies where GradeMate still needs design-review evidence. The [original Python design review](https://github.com/khatchapuridzeluka/antrophic/blob/8428900cc335232ab164e168bd35e9165b9af609/docs/DESIGN-REVIEW.md) records the earlier submission.

## 1 · Problem, users, and success criteria

Programming instructors need to reconcile submission versions, test student programs, apply a rubric consistently, and explain their grades. GradeMate combines those steps in an instructor workspace. The team will use a synthetic Classroom course to measure agreement against independent reference grades, total time and model cost for 30 submissions, and whether the assignment CSV matches the instructor approvals. [Measurable criteria](spec.md#success-measures)

## 2 · Architecture and data flow

```mermaid
flowchart TD
    Classroom["Read-only Classroom and Drive"] --> API["ASP.NET Core API and job worker"]
    UI["Instructor review and approval"] <--> API
    API <--> Storage["Postgres and local snapshots"]
    API --> Sandbox["Isolated Java sandbox"]
    Sandbox --> Model["Claude via recorded model calls"]
    API --> Model
    Model --> API
```

The API stores submissions and assignment instructions as versioned snapshots. Java compilation and tests supply evidence for rubric grading. The model writes drafts and feedback, proposes tests and adapters, and supports chat and analysis. The job worker runs these operations and records their results. The instructor approves individual reports; assignment export selects the latest approved report for each student. The [app architecture](application/README.md#architecture) and [API guide](application/API.md) show the implementation paths. The policy endpoint ranks a synthetic corpus and returns exact cited excerpts or a refusal. An embedding-backed, model-generated path and a validated image-confidence route remain open.

## 3 · Risks and controls

| Risk | Existing control and next check | Owner role |
|---|---|---|
| A draft assigns a wrong grade | Instructor approves each report. Compare draft scores with independent synthetic reference grades. | Eval keeper |
| Student text tries to control the model | The grading prompt treats submissions as data. Exercise the boundary on synthetic submissions and turn a finding into a regression test. | Feature lead |
| Student code reaches the host or network | Docker sandbox and disabled networking. Run the sandbox tests and record the result. | Feature lead |
| Personal data reaches prompts or logs | Use synthetic courses for all evidence. Refactor the inherited identity-bearing tools and verify memory ownership and deletion. | Repo keeper |
| Missing evidence produces a confident answer | Add source validation and refusal for retrieval, and apply the existing lab confidence policy to .NET image extraction. | Eval keeper |

## 4 · Evaluation

The active app includes service and sandbox tests and a comparison view for drafts and instructor reports. Run the synthetic export regression test in the migration CI. For Lab 4, run the active app on a five-question retrieval set and commit both the results and the tuning decision. The .NET policy evaluator has the ten-case rubric mix. Link passing and deliberately failing CI runs. Apply the threshold to the app that generated the answers. [Course checklist](course-status.md)

## 5 · Token budget

`RecordingLanguageModel` and the model usage view provide token counts and latency. The team will collect a 30-submission synthetic run with the model and pricing recorded. Derive the monthly estimate by multiplying the measured mean grading cost by expected assignments and submissions. Compare retrieval against full-context input on the same questions and publish the token, cost, latency, and quality differences. This draft carries no measured budget for the migration branch. [Usage recorder](../src/GradeMate.Application/Services/RecordingLanguageModel.cs)

## 6 · Team, roles, and decisions

Follow the team workflow for reviewed changes. Maintain the evidence and individual homework in their existing course paths. [Team rules](TEAM-REPO.md) · [Delegation log](delegation-log.md) · [Instructor approval decision](<decisions/0002 instructor approves every grade.md>) · [.NET migration decision](decisions/0006-adopt-dotnet.md)
