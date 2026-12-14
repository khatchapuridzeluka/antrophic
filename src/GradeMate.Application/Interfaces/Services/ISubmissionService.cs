using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface ISubmissionService
{
    Task<IReadOnlyList<SubmissionResponse>> GetSubmissionsAsync(string courseId, string assignmentId, CancellationToken cancellationToken = default);
}
