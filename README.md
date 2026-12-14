# GradeMate

GradeMate helps programming instructors review Java submissions. It fetches work from Google Classroom with read-only access, runs checks in Docker, and drafts rubric-based feedback. The instructor reviews and approves each report.

The product is the ASP.NET Core 10 and React application under `src/` and `frontend/`. The [team spec](docs/spec.md) defines the current scope and measurable acceptance criteria. The [course checklist](docs/course-status.md) tracks the checkpoints and the evidence each one still needs.

## Run the application

Use .NET 10, Node.js 24, and Docker. Follow the [application setup](docs/application/README.md#getting-started) to configure local PostgreSQL, OAuth, the instructor allowlist, and a model key. Use a synthetic Classroom course for team development, demos, and evaluation.

From the repository root:

```bash
dotnet tool restore
dotnet build
docker build -t ta-java:27 sandbox/java
dotnet run --project src/GradeMate.WebAPI --launch-profile https
```

In another terminal, from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. For contributor verification, run `dotnet test --project tests/GradeMate.Tests` from the repository root and `npm run build` from `frontend/`. Build the sandbox image and start Docker before running the backend suite so the sandbox tests can run.

## Policy evaluation

Open **Policy questions** in GradeMate to ask about the checked-in grading and privacy rules. Run the [ten-case policy evaluator](evals/grademate/README.md) with `dotnet run --project evals/grademate`.

## Course evidence

- The [design review](docs/DESIGN-REVIEW.md) and [course checklist](docs/course-status.md) cover the active .NET application. The [audit](docs/audit.md), [gate proof](docs/gate-proof.md), and root Python eval runner record the earlier FastAPI implementation.
- Use the [team repository rules](docs/TEAM-REPO.md), [team contract](TEAM-CONTRACT.md), [delegation log](docs/delegation-log.md), and [individual journals](docs/journal/) when preparing a reviewed PR or milestone submission.
