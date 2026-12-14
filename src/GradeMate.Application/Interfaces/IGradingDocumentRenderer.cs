using GradeMate.Application.Models;

namespace GradeMate.Application.Interfaces;

public interface IGradingDocumentRenderer
{
    byte[] RenderPdf(GradingDocument document);
}
