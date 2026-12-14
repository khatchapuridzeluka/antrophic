namespace GradeMate.Application.Services;

public sealed record PolicyAnswer(string Answer, IReadOnlyList<PolicyCitation> Citations, bool Grounded);
