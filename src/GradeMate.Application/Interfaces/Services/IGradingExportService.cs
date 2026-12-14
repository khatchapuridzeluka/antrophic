using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IGradingExportService
{
    Task<ExportedFile> ExportApprovedCsvAsync(string courseId, string assignmentId, CancellationToken cancellationToken = default);

    Task<ExportedFile?> ExportPdfAsync(Guid gradingId, CancellationToken cancellationToken = default);
}
