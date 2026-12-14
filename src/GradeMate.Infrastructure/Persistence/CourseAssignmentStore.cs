using Microsoft.EntityFrameworkCore;
using GradeMate.Application.Interfaces;
using GradeMate.Domain.Ingestion;

namespace GradeMate.Infrastructure.Persistence;

public class CourseAssignmentStore(AppDbContext db) : ICourseAssignmentStore
{
    public async Task<IReadOnlyList<CourseAssignment>> GetByCourseAsync(
        SubmissionSource source, string courseId, CancellationToken cancellationToken = default) =>
        await db.CourseAssignments
            .Where(a => a.Source == source && a.CourseId == courseId)
            .ToListAsync(cancellationToken);

    public void Add(CourseAssignment assignment) => db.CourseAssignments.Add(assignment);

    public Task SaveChangesAsync(CancellationToken cancellationToken = default) => db.SaveChangesAsync(cancellationToken);
}
