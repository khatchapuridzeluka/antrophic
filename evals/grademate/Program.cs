using System.Reflection;
using System.Text.Json;
using GradeMate.Application.Services;
using GradeMate.Evals;

if (args.Length > 1 || (args.Length == 1 && args[0] != "--disable-retrieval"))
{
    Console.Error.WriteLine("Usage: dotnet run --project evals/grademate [-- --disable-retrieval]");
    return 2;
}

using var fixture = Assembly.GetExecutingAssembly().GetManifestResourceStream("GradeMate.Policy.Golden")
    ?? throw new InvalidOperationException("The policy golden set is missing.");
var cases = JsonSerializer.Deserialize<GoldenCase[]>(fixture, JsonSerializerOptions.Web)
    ?? throw new InvalidOperationException("The policy golden set is empty.");
var expectedMix = new[] { ("edge", 2), ("factual", 3), ("format", 1), ("reasoning", 2), ("refusal", 2) };
var actualMix = cases.GroupBy(item => item.Kind).OrderBy(group => group.Key, StringComparer.Ordinal)
    .Select(group => (group.Key, group.Count()));
if (!expectedMix.SequenceEqual(actualMix) || cases.Length != cases.Select(item => item.Id).Distinct().Count()
    || cases.Any(item => string.IsNullOrWhiteSpace(item.Why)))
{
    Console.Error.WriteLine("The policy golden set must have ten distinct cases in the required mix, each with a rationale.");
    return 2;
}

var service = new PolicyQuestionService();
var k = args.Length == 0 ? 2 : 0;
var passes = 0;
foreach (var item in cases)
{
    var answer = service.Ask(item.Question, k);
    var passed = Passes(item, answer);
    if (passed)
    {
        passes++;
    }

    Console.WriteLine($"{(passed ? "PASS" : "FAIL")} {item.Id} ({item.Kind})");
    if (!passed)
    {
        Console.WriteLine(answer.Answer);
    }
}

const decimal Threshold = 0.70m;
var rate = (decimal)passes / cases.Length;
Console.WriteLine(FormattableString.Invariant($"GradeMate policy golden set: {passes}/{cases.Length}; pass rate {rate:F2}; threshold {Threshold:F2}."));
return rate >= Threshold ? 0 : 1;

static bool Passes(GoldenCase item, PolicyAnswer answer)
{
    if (item.Kind == "refusal")
    {
        return !answer.Grounded && answer.Citations.Count == 0
            && answer.Answer.StartsWith("I don't have enough information", StringComparison.Ordinal);
    }

    return answer.Grounded
        && item.Sources.Order(StringComparer.Ordinal).SequenceEqual(
            answer.Citations.Select(citation => citation.Id).Order(StringComparer.Ordinal))
        && item.AllPhrases.All(phrase => answer.Answer.Contains(phrase, StringComparison.OrdinalIgnoreCase))
        && (item.Kind != "format" || answer.Citations.All(citation => citation.Path.EndsWith(".md", StringComparison.Ordinal)));
}
