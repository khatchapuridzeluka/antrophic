using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IModelHealthService
{
    Task<ModelHealthResponse> CheckAsync(CancellationToken cancellationToken = default);
}
