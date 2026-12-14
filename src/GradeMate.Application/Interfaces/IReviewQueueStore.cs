using GradeMate.Application.Models;
using GradeMate.Domain.Ingestion;

namespace GradeMate.Application.Interfaces;

public interface IReviewQueueStore
{
    Task<IReadOnlyList<LatestVersionRow>> GetLatestVersionsAsync(SubmissionSource source, CancellationToken cancellationToken = default);

    Task<IReadOnlyList<DraftRow>> GetDraftsAsync(SubmissionSource source, CancellationToken cancellationToken = default);
}
