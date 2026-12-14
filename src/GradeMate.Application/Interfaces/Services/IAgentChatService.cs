using GradeMate.Application.Contracts;

namespace GradeMate.Application.Interfaces.Services;

public interface IAgentChatService
{
    Task<ChatResponse> ReplyAsync(ChatRequest request, CancellationToken cancellationToken = default);
}
