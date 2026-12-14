using GradeMate.Application.Models;

namespace GradeMate.Application.Interfaces;

public interface IDocumentReader
{
    bool CanRead(string fileName, string? mediaType);

    ReadDocument? Read(byte[] content);
}
