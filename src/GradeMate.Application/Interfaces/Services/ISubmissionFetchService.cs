using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface ISubmissionFetchService
{
    Task<FetchSummary> FetchAsync(string courseId, string assignmentId, CancellationToken cancellationToken = default);
}
