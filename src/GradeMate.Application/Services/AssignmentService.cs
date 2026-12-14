using GradeMate.Application.Contracts;
using GradeMate.Application.Interfaces;
using GradeMate.Application.Interfaces.Services;

namespace GradeMate.Application.Services;

public class AssignmentService : IAssignmentService
{
    private readonly ISubmissionSource _submissionSource;

    public AssignmentService(ISubmissionSource submissionSource)
    {
        _submissionSource = submissionSource;
    }

    public async Task<IReadOnlyList<AssignmentResponse>> GetAssignmentsAsync(string courseId, CancellationToken cancellationToken = default)
    {
        var assignments = await _submissionSource.GetAssignmentsAsync(courseId, cancellationToken);

        return assignments.OrderByDescending(a => a.CreatedAt).ToList();
    }
}
