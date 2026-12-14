using GradeMate.Application.Services;

namespace GradeMate.Tests.Application;

public class PolicyQuestionServiceTests
{
    [Fact]
    public void EveryGroundedAnswerUsesOnlyIndexedExcerpts()
    {
        var result = new PolicyQuestionService().Ask("Does the instructor approve individual reports for CSV export?");
        Assert.True(result.Grounded);
        Assert.NotEmpty(result.Citations);
        Assert.Equal(string.Join("\n\n", result.Citations.Select(source => $"{source.Quote} [{source.Id}]")), result.Answer);

        var assembly = typeof(PolicyQuestionService).Assembly;
        foreach (var source in result.Citations)
        {
            using var stream = assembly.GetManifestResourceStream($"GradeMate.Policy.{source.Id}.md");
            Assert.NotNull(stream);
            using var reader = new StreamReader(stream);
            Assert.Equal(reader.ReadToEnd().Trim(), source.Quote);
            Assert.Equal($"data/grademate/corpus/{source.Id}.md", source.Path);
        }
    }

    [Fact]
    public void DisabledRetrievalRefusesEvenAnInScopeQuestion()
    {
        var result = new PolicyQuestionService().Ask("Instructor approve reports for CSV export", k: 0);
        Assert.False(result.Grounded);
        Assert.Empty(result.Citations);
    }
}
