using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IReviewQueueService
{
    Task<ReviewQueueResponse> GetAsync(CancellationToken cancellationToken = default);
}
