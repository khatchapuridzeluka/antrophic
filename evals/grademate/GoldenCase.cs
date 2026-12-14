namespace GradeMate.Evals;

internal sealed record GoldenCase
{
    public required string Id { get; init; }

    public required string Kind { get; init; }

    public required string Question { get; init; }

    public required string[] Sources { get; init; }

    public required string[] AllPhrases { get; init; }

    public required string Why { get; init; }
}
