using GradeMate.Domain.Grading;

namespace GradeMate.Application.Contracts;

public record GradeChange
{
    public required GradeEventKind Kind { get; init; }
    public double? PointsEarned { get; init; }
    public double? MaxPoints { get; init; }
    public required DateTimeOffset At { get; init; }
}
