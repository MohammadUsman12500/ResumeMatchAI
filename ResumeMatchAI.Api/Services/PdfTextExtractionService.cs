using UglyToad.PdfPig;

namespace ResumeMatchAI.Api.Services;

public class PdfTextExtractionService
{
    public string ExtractText(IFormFile file)
    {
        using var stream = file.OpenReadStream();
        using var document = PdfDocument.Open(stream);

        var text = string.Join(Environment.NewLine,
            document.GetPages().Select(page => page.Text));

        return text;
    }
}
