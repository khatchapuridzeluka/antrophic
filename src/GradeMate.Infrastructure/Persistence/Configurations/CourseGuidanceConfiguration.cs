using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using GradeMate.Domain.Grading;

namespace GradeMate.Infrastructure.Persistence.Configurations;

public class CourseGuidanceConfiguration : IEntityTypeConfiguration<CourseGuidance>
{
    public void Configure(EntityTypeBuilder<CourseGuidance> builder)
    {
        builder.ToTable("course_guidance");
        builder.HasKey(g => g.CourseId);
        builder.Property(g => g.Text).HasMaxLength(CourseGuidance.MaxTextLength);
    }
}
