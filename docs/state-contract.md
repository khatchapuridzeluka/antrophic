# Instructor session state

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

| Data | Purpose and scope | Lifetime | Written when | Deletion and location |
|---|---|---|---|---|
| Question and answer pairs | Support a follow-up in the same authenticated instructor session. The newest prior question is included when `follow_up` is true. | One hour and at most six pairs per session. | `POST /chat` with `remember` set to true. | `DELETE /me/memory` with the session header. Stored in `turns` in `data/memory.sqlite3` by default. |
| Selected assignment ID | Supplies the current assignment to chat in the same authenticated instructor session. | 24 hours. | An instructor explicitly calls `PUT /me/memory/assignment`. | Same endpoint for deletion. Stored in `assignments` in the same database. |

Set `GRADEMATE_INSTRUCTOR` and `GRADEMATE_PLAN_TOKEN` on the server. These routes use a bearer token and an opaque `X-Session` header. That configuration represents one instructor per deployment. Memory stores a hash of the instructor identifier. It excludes recordings, inferred profile facts and context from other instructor sessions. Use synthetic course data during development.

`GET /me/memory` shows the current rows. Reads hide expired rows immediately. Chat and assignment writes also trigger cleanup. The existing operational logs have their own retention behavior, described in the [audit](audit.md).

`POST /chat/stream` requests streamed structured output from the model and records time to first token in the usage log. It emits the verified text after the citation checks finish and includes usage data in its final SSE event. A live-provider walkthrough is pending.
