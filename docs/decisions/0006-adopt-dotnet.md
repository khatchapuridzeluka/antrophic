# 0006 · Adopt the .NET GradeMate application

**Date** 2026-12-15

**Status** Proposed for teammate review

The team wants to use the imported Teaching Assistant application as the GradeMate product. It provides the Classroom intake, Java sandbox, rubric drafts, and instructor review workflow in one application.

We use `teaching-assistant/` as the application directory and keep course submissions at the repository root. New development and evaluation target ASP.NET Core, React, and the Java grading path. The course's earlier FastAPI implementation and its evidence stay traceable in Git. The new root Actions workflow tests the imported code and has no deployment job.

The earlier scope accepted only Python submissions for its intake slice. Java replaces that policy for the active application. A rubric claim now requires an equivalent behavior and evidence from the .NET app. The [course checklist](../course-status.md) records the work that still needs implementation or verification.
