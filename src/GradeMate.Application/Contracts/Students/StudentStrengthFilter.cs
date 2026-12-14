using GradeMate.Domain.Grading;
using GradeMate.Domain.Profiling;

namespace GradeMate.Application.Contracts;

public record StudentStrengthFilter
{
    public string? AssignmentId { get; init; }
    public MistakeCategory? Category { get; init; }
    public StrengthLabel? Label { get; init; }
}
