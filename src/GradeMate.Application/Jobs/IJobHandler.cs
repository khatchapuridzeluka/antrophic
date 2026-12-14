using GradeMate.Domain.Jobs;

namespace GradeMate.Application.Jobs;

public interface IJobHandler
{
    JobType Type { get; }

    Task<string?> RunAsync(string payload, CancellationToken cancellationToken);
}
