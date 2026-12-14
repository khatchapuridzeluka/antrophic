using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IGradebookService
{
    Task<GradebookResponse> GetAsync(string courseId, CancellationToken cancellationToken = default);

    Task<byte[]> ExportCsvAsync(string courseId, CancellationToken cancellationToken = default);
}
