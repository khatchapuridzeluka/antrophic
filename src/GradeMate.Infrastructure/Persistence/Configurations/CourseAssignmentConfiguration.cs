using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using GradeMate.Domain.Ingestion;

namespace GradeMate.Infrastructure.Persistence.Configurations;

public class CourseAssignmentConfiguration : IEntityTypeConfiguration<CourseAssignment>
{
    public void Configure(EntityTypeBuilder<CourseAssignment> builder)
    {
        builder.HasKey(a => a.Id);
        builder.Property(a => a.Id).ValueGeneratedNever();
        builder.Property(a => a.Source).HasConversion<string>();

        builder.HasIndex(a => new { a.Source, a.ExternalAssignmentId }).IsUnique();
        builder.HasIndex(a => a.CourseId);
    }
}
