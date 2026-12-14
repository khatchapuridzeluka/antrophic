using GradeMate.Application.Interfaces.Services;
using GradeMate.Domain.Jobs;

namespace GradeMate.Application.Jobs;

public class RunTestsJobHandler : IJobHandler
{
    private readonly ITestRunService _testRuns;

    public RunTestsJobHandler(ITestRunService testRuns)
    {
        _testRuns = testRuns;
    }

    public JobType Type => JobType.RunTests;

    public async Task<string?> RunAsync(string payload, CancellationToken cancellationToken)
    {
        var input = JobPayloads.Read<RunTestsPayload>(payload);
        await _testRuns.RunAsync(input.TestSetId, input.VersionId, input.NewAdapter, cancellationToken);
        return null;
    }
}
