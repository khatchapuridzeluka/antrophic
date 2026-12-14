using GradeMate.Domain.Grading;
using GradeMate.Domain.Profiling;

namespace GradeMate.Application.Contracts;

public record StudentMistakeFilter
{
    public string? AssignmentId { get; init; }
    public MistakeCategory? Category { get; init; }
    public MistakeSeverity? Severity { get; init; }
    public MistakeLabel? Label { get; init; }
}
