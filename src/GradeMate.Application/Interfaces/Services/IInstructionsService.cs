using GradeMate.Application.Contracts;
using GradeMate.Application.Models;

namespace GradeMate.Application.Interfaces.Services;

public interface IInstructionsService
{
    Task<StoredInstructionsResponse?> GetLatestAsync(string assignmentId, CancellationToken cancellationToken = default);

    Task<StoredFileContent?> OpenFileAsync(string assignmentId, Guid contentId, CancellationToken cancellationToken = default);
}
