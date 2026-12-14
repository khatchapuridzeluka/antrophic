using GradeMate.Application.Contracts;
using GradeMate.Domain.Usage;

namespace GradeMate.Application.Interfaces.Services;

public interface IModelUsageService
{
    Task<ModelUsageResponse> GetAsync(int days, ModelCallPurpose? purpose, CancellationToken cancellationToken = default);
}
