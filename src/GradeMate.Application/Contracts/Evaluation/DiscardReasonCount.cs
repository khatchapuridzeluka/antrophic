using GradeMate.Domain.Grading;

namespace GradeMate.Application.Contracts;

public record DiscardReasonCount
{
    public DiscardReason? Reason { get; init; }
    public required int Count { get; init; }
}
