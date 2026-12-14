# GradeMate team specification

GradeMate helps university programming instructors collect, test, and review student submissions. It keeps the instructor responsible for the final grade and records the evidence behind an AI draft.

**Implementation.** ASP.NET Core 10, React, PostgreSQL, and an isolated Java sandbox. The product lives in [src/](../src/) and [frontend/](../frontend/). C# is the application language and Java is the supported grading language for this scope. The team previously used a Python/FastAPI slice for its course checkpoints. [Migration decision](decisions/0006-adopt-dotnet.md)

## Users and scope

The primary user is an instructor who grades a programming assignment for 30 or more students. The instructor signs in, connects a synthetic Classroom course for development and demonstrations, fetches an assignment and its submissions, and reviews the resulting drafts. Students are affected by the grades and have no direct UI in this capstone.

The pipeline is read-only Classroom and Drive intake, versioned files, Java compile and test evidence, an AI draft based on the rubric, instructor approval, and approved CSV export. Postgres stores operational records and the job queue. Submission files live in local snapshot storage outside the repository. [Setup and architecture](application/README.md)

## Acceptance criteria

| ID | Observable behavior | Verification |
|---|---|---|
| AC1 | An instructor can fetch an assignment and see who turned in work and who did not. A changed submission gets a new version without replacing an earlier draft. | Exercise a synthetic Classroom course and inspect the assignment table and version history. |
| AC2 | The app stores supported artifacts outside Git. The Java path extracts source for compile and test jobs. Unreadable or unsupported work appears in the interface for instructor review. | Use synthetic source, an archive, and an unreadable submission. Check the fetch or extraction result for each. |
| AC3 | Student code runs through the Docker sandbox with networking disabled and bounded execution. Compile and test results go to the draft as evidence. | Build the sandbox image and run the backend Docker tests. Inspect a run for a compiling, failing, and timing-out fixture. |
| AC4 | A draft contains a structured score and feedback based on the rubric and available evidence. The instructor can edit it and approve one report at a time. | Run service tests and review a draft from a synthetic assignment. Check the report state before and after approval. |
| AC5 | The assignment CSV has one record per student with an approved report, using the latest approval for that assignment. An in-review report does not qualify. The endpoint does not write to Classroom. | Use 10 approved and 20 in-review records and check that the CSV contains 10 data rows. Test assignment isolation and duplicate approvals. |
| AC6 | The grading flow treats submitted text as data. A malicious instruction in a submission cannot change tool permissions or finalize a grade. Red-team findings must be reproducible with synthetic input. | Save a paired run for the same synthetic submission with and without the untrusted text. Record a real finding, a regression test, and the before-and-after CI evidence. This is open in the migration. |
| AC7 | Model call records support a tokens, cost, and latency report. Model tools resolve caller identity from the session. Student names and emails stay out of prompts and logs. | Inspect model-call records and test tool inputs, outputs, and logs with synthetic identities. Inherited tools still need privacy work. |
| AC8 | The capstone walkthrough shows a validated low-confidence image path, a rubric answer with checked citations, and refusal when the evidence is insufficient. | Run the ten-case policy gate against the active application. Add separate live model retrieval and low-confidence image evidence before claiming the complete walkthrough. |

## Success measures

| Measure | Capstone target | Evidence to produce |
|---|---|---|
| Draft score agreement | At least 8 out of 10 synthetic drafts are within 10% of the assignment maximum of an independently assigned instructor score. | Publish the synthetic fixture, blind reference scores, and comparison. |
| Throughput | A 30-submission synthetic run completes within 15 minutes. Count failures and cases that need manual review. | Commit the elapsed time and terminal-state counts with the version, model, and configuration. |
| Cost | Average model cost stays under $0.02 across that 30-submission run, including retries. | Commit an anonymized aggregate from the model-call records, including pricing assumptions. |
| Review gate | Ten approvals across 30 test submissions produce exactly ten CSV records. | Run the approval export regression test and include a synthetic walkthrough. |

Targets require a new run on the active app. The imported app's earlier agreement figures used teacher reports that started from AI drafts. Those figures can describe that sample with its caveat. [Imported evaluation report](application/README.md#evaluation-results)

## Safety boundaries

Classroom and Drive access stays read-only. Keep keys, live student submissions, and personally identifying records outside Git. Use synthetic content for product tests and milestone evidence. Instructor approval, sandbox isolation, and source validation are separate controls. The course checklist tracks inherited gaps around tool scope, memory expiration and deletion, citation checking, and the confirmation gate. [Course checklist](course-status.md)

## Course verification

Use the [test workflow](../.github/workflows/grademate-dotnet.yml) and follow the [team repository rules](TEAM-REPO.md). Record the implementation, test, and run for every claim. The earlier Python labs and their evidence stay attached to the commits where they ran. [Previous team spec](https://github.com/khatchapuridzeluka/antrophic/blob/8428900cc335232ab164e168bd35e9165b9af609/docs/spec.md)
