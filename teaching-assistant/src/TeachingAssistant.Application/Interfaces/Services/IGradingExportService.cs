using TeachingAssistant.Application.Contracts;

namespace TeachingAssistant.Application.Interfaces.Services;

public interface IGradingExportService
{
    Task<ExportedFile> ExportApprovedCsvAsync(string courseId, string assignmentId, CancellationToken cancellationToken = default);

    Task<ExportedFile?> ExportPdfAsync(Guid gradingId, CancellationToken cancellationToken = default);
}
