# Supervised assignment intake

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

1. Prepare intake for a local GradeMate assignment and show the instructor what will be unpacked.
2. The model can list submissions and propose ingest through the existing tool contracts.
3. Ingest through `/plan` waits for the instructor to confirm its action ID through `/plan/confirm`.
4. The planning turn stops after four model calls. Proposals expire after ten minutes and each ID can be claimed once.
5. The instructor sees the tool name and assignment ID before confirming. The API derives identity from the server's `GRADEMATE_INSTRUCTOR` setting and authenticates the request using `GRADEMATE_PLAN_TOKEN`.

The plan store is process-local. Serve these endpoints on one worker with HTTPS for a remote deployment. The existing Lab 5 `/act` and MCP interfaces remain separate from the supervised flow. The test suite exercises the new flow with synthetic submissions and an offline model.
