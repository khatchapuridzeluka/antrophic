using GradeMate.Domain.Ingestion;

namespace GradeMate.Application.Models;

public record ExtractableFile
{
    public required string StoredName { get; init; }
    public required ContentKind Kind { get; init; }
}
