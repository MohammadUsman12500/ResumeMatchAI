namespace ResumeMatchAI.Api.DTOs;

public class UploadResumeRequestDto
{
    public string JobDescription { get; set; } = string.Empty;

    public IFormFile ResumeFile { get; set; } = default!;
}
