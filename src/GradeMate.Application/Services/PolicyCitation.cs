namespace GradeMate.Application.Services;

public sealed record PolicyCitation
{
    public required string Id { get; init; }

    public required string Path { get; init; }

    public required string Quote { get; init; }
}
