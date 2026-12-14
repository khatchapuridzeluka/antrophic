namespace GradeMate.Application.Services;

public sealed record PolicyAnswer
{
    public required string Answer { get; init; }

    public required IReadOnlyList<PolicyCitation> Citations { get; init; }

    public required bool Grounded { get; init; }
}
