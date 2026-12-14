using GradeMate.Application.Models;

namespace GradeMate.Application.Interfaces;

public interface IRemoteFileSource
{
    Task<RemoteFile> GetFileAsync(string fileId, CancellationToken cancellationToken = default);

    Task DownloadAsync(RemoteFile file, Stream destination, CancellationToken cancellationToken = default);
}
