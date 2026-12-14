# Tool contracts · GradeMate

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

## `list_submissions` · Lab 5 team tool

**In one sentence, for the model:** List every enrolled student for one assignment with state and attachment count. Reads only.

| | |
|---|---|
| **Effect** | reads |
| **Undo** | nothing to undo |
| **Idempotent?** | yes |
| **Offered to** | everyone, including visitors |
| **Identity from** | not needed |
| **Touches** | `GRADEMATE_COURSE_ROOT/<assignment_id>/roster.json` and submission folders, read only |
| **Must never** | accept a filesystem path, or return names/emails from the roster |

**Inputs**

| Argument | Type | Constraint | Description |
|---|---|---|---|
| `assignment_id` | string | pattern `^a[0-9]{2}$` | Assignment id, like a01 |

**Expected failures**

| When | Message |
|---|---|
| unknown assignment | There is no assignment a99 in the course drop. Use an id like a01 that exists in the fixture. |

## `ingest_submissions` · HW2 · kalandadze

**In one sentence, for the model:** Unpack every submission for one assignment into the work folder (.py only). Adds files; never deletes the source drop.

| | |
|---|---|
| **Effect** | adds (writes under `GRADEMATE_WORK_DIR` only) |
| **Undo** | delete `data/work/<assignment_id>/` |
| **Idempotent?** | yes for outcomes: a second call re-ingests to the same summary |
| **Offered to** | signed-in instructor only (`tools_for`) |
| **Identity from** | `X-Instructor-Id` header / `GRADEMATE_INSTRUCTOR` via `Resolve(...)`. Never an argument |
| **Touches** | course drop (read) and `GRADEMATE_WORK_DIR` (write) |
| **Must never** | take a path or instructor id from the model, or modify the source drop |

**Inputs**

| Argument | Type | Constraint | Description |
|---|---|---|---|
| `assignment_id` | string | pattern `^a[0-9]{2}$` | Assignment id, like a01 |

**Expected failures**

| When | Message |
|---|---|
| unknown assignment | There is no assignment … Call list_submissions first with a known id like a01. |
| visitor | no tool named 'ingest_submissions' is available |
| identity in args | invalid arguments: … extra … instructor |

## HW2 owners

| Member | GitHub | Function for HW2 |
|---|---|---|
| Luka Kalandadze | kalandadze | `ingest_submissions` (wraps `unpack.ingest`) |
| Luka Khachapuridze | khatchapuridzeluka | TBD (must differ; e.g. draft-grade export helper) |
| Davit Vacheishvili | Vache7722 | TBD (must differ; e.g. grounded `ask_course`) |
