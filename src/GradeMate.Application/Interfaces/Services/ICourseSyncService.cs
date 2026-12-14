using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface ICourseSyncService
{
    Task<CourseSyncSummary> SyncAsync(string courseId, CancellationToken cancellationToken = default);
}
