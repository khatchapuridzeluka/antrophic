using GradeMate.Application.Contracts;
using GradeMate.Application.Models;

namespace GradeMate.Application.Interfaces.Services;

public interface IStudentService
{
    Task<CourseStudentsResponse> GetCourseStudentsAsync(string courseId, CancellationToken cancellationToken = default);

    Task<StudentPhoto?> OpenPhotoAsync(string externalUserId, CancellationToken cancellationToken = default);
}
