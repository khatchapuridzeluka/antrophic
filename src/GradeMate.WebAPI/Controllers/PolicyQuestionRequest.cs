using System.ComponentModel.DataAnnotations;

namespace GradeMate.WebAPI.Controllers;

public sealed record PolicyQuestionRequest([Required, StringLength(500)] string Question);
