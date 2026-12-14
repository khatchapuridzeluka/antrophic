# GradeMate policy golden set

The evaluator calls the same citation-and-refusal service as the authenticated **Policy questions** page. The ten cases use the synthetic [GradeMate application corpus](../../data/grademate/corpus/) and are independent of Classroom, model keys, and the Python checkpoint suite. Questions map to exact excerpts with ranked lexical retrieval. The feature does not generate model-authored answers or use embeddings.

Run from the repository root with .NET 10:

```bash
dotnet run --project evals/grademate
dotnet run --project evals/grademate -- --disable-retrieval
```

The gate requires 70%. The second command is the negative control: it removes all retrieved excerpts, so only the two refusal cases should pass. The evaluator prints the failing case IDs and exits 1 below the threshold. The [workflow](../../.github/workflows/grademate-dotnet.yml) runs the normal gate.

To document the deliberate red run for A1, use a disposable pull request that passes `-- --disable-retrieval` in the golden step. Record the failed job and close that PR without merging. This local setup does not establish either Actions link or the branch protection state. The course's independent human-versus-judge comparison and live measurement remain separate evidence.
