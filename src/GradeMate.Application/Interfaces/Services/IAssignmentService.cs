using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IAssignmentService
{
    Task<IReadOnlyList<AssignmentResponse>> GetAssignmentsAsync(string courseId, CancellationToken cancellationToken = default);
}
