using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IStudentOverviewService
{
    Task<StudentOverviewResponse> GetAsync(string courseId, string studentId, CancellationToken cancellationToken = default);
}
