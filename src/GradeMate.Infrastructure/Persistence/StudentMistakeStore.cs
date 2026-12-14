using Microsoft.EntityFrameworkCore;
using GradeMate.Application.Interfaces;
using GradeMate.Domain.Grading;
using GradeMate.Domain.Profiling;

namespace GradeMate.Infrastructure.Persistence;

public class StudentMistakeStore(AppDbContext db) : IStudentMistakeStore
{
    public async Task<IReadOnlyList<StudentMistake>> GetByReportAsync(Guid reportId, CancellationToken cancellationToken = default) =>
        await db.StudentMistakes
            .Where(m => m.ReportId == reportId)
            .ToListAsync(cancellationToken);

    public async Task<IReadOnlyList<StudentMistake>> GetByStudentAsync(
        string courseId, string studentId, CancellationToken cancellationToken = default) =>
        await db.StudentMistakes
            .Where(m => m.CourseId == courseId && m.StudentId == studentId)
            .Where(m => db.Gradings.Any(g => g.Id == m.GradingId && g.Status == GradingStatus.Draft))
            .OrderByDescending(m => m.ApprovedAt)
            .ToListAsync(cancellationToken);

    public void AddRange(IEnumerable<StudentMistake> mistakes) => db.StudentMistakes.AddRange(mistakes);

    public void RemoveRange(IEnumerable<StudentMistake> mistakes) => db.StudentMistakes.RemoveRange(mistakes);
}
