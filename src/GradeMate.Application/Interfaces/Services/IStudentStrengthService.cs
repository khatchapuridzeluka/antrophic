using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IStudentStrengthService
{
    Task<StudentStrengthsResponse> GetAsync(
        string courseId, string studentId, StudentStrengthFilter? filter = null, CancellationToken cancellationToken = default);
}
