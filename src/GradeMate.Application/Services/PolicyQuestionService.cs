using System.Text.RegularExpressions;

namespace GradeMate.Application.Services;

/// <summary>Answers instructor questions with exact excerpts from the checked-in GradeMate policy corpus.</summary>
public sealed class PolicyQuestionService
{
    private const string ResourcePrefix = "GradeMate.Policy.";
    private const string Refusal = "I don't have enough information in the GradeMate policy sources.";

    private static readonly Regex Words = new("[a-z0-9]+", RegexOptions.CultureInvariant);
    private static readonly HashSet<string> StopWords = new(StringComparer.Ordinal)
    {
        "a", "an", "and", "are", "can", "could", "do", "does", "for", "how", "i", "if", "in", "is", "it",
        "me", "of", "on", "or", "tell", "the", "to", "use", "what", "when", "where", "which", "who", "why", "with",
    };

    private readonly Passage[] _passages;

    public PolicyQuestionService()
    {
        var assembly = typeof(PolicyQuestionService).Assembly;
        _passages = assembly.GetManifestResourceNames()
            .Where(name => name.StartsWith(ResourcePrefix, StringComparison.Ordinal))
            .Select(name =>
            {
                using var stream = assembly.GetManifestResourceStream(name)
                    ?? throw new InvalidOperationException($"Missing policy resource {name}.");
                using var reader = new StreamReader(stream);
                var text = reader.ReadToEnd().Trim();
                var fileName = name[ResourcePrefix.Length..];
                return new Passage
                {
                    Id = Path.GetFileNameWithoutExtension(fileName),
                    Path = $"data/grademate/corpus/{fileName}",
                    Text = text,
                    Terms = Terms(text),
                };
            })
            .ToArray();
    }

    public PolicyAnswer Ask(string question, int k = 2)
    {
        var terms = Terms(question);
        var citations = _passages
            .Select(passage => new { Passage = passage, Score = terms.Count(passage.Terms.Contains) })
            .Where(candidate => candidate.Score >= 2 && candidate.Score * 2 >= terms.Count)
            .OrderByDescending(candidate => candidate.Score)
            .ThenBy(candidate => candidate.Passage.Id, StringComparer.Ordinal)
            .Take(k)
            .Select(candidate => new PolicyCitation
            {
                Id = candidate.Passage.Id,
                Path = candidate.Passage.Path,
                Quote = candidate.Passage.Text,
            })
            .ToArray();

        var grounded = citations.Length > 0;
        return new PolicyAnswer
        {
            Answer = grounded
                ? string.Join("\n\n", citations.Select(citation => $"{citation.Quote} [{citation.Id}]"))
                : Refusal,
            Citations = citations,
            Grounded = grounded,
        };
    }

    private static HashSet<string> Terms(string text)
    {
        return Words.Matches(text.ToLowerInvariant())
            .Select(match => match.Value)
            .Where(word => !StopWords.Contains(word))
            .ToHashSet(StringComparer.Ordinal);
    }

    private sealed record Passage
    {
        public required string Id { get; init; }

        public required string Path { get; init; }

        public required string Text { get; init; }

        public required HashSet<string> Terms { get; init; }
    }
}
