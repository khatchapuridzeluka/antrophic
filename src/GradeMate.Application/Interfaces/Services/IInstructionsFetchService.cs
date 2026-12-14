using GradeMate.Application.Contracts;
using GradeMate.Application.Models;

namespace GradeMate.Application.Interfaces.Services;

public interface IInstructionsFetchService
{
    Task<InstructionsFetchResult> FetchAsync(
        string courseId, string courseName, AssignmentResponse assignment, CancellationToken cancellationToken = default);
}
