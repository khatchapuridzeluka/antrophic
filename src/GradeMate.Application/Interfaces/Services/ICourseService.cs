using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface ICourseService
{
    Task<IReadOnlyList<CourseResponse>> GetCoursesAsync(CancellationToken cancellationToken = default);
}
