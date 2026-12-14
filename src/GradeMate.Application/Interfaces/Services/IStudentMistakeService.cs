using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IStudentMistakeService
{
    Task<StudentMistakesResponse> GetAsync(
        string courseId, string studentId, StudentMistakeFilter? filter = null, CancellationToken cancellationToken = default);
}
