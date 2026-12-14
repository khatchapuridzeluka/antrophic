using GradeMate.Application.Services;
using Microsoft.AspNetCore.Mvc;

namespace GradeMate.WebAPI.Controllers;

[ApiController]
[Route("policy/questions")]
public sealed class PolicyQuestionsController(PolicyQuestionService policy, ILogger<PolicyQuestionsController> logger) : ControllerBase
{
    /// <summary>Answers from the GradeMate policy corpus or refuses when evidence is insufficient.</summary>
    [HttpPost]
    public ActionResult<PolicyAnswer> Ask(PolicyQuestionRequest request)
    {
        var result = policy.Ask(request.Question);
        logger.LogInformation(
            "Policy question finished. Grounded: {Grounded}; citations: {CitationCount}", result.Grounded, result.Citations.Count);
        return Ok(result);
    }
}
