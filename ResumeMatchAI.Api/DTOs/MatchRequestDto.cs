namespace ResumeMatchAI.Api.DTOs;

public class MatchRequestDto
{
    public string JobDescription { get; set; } = string.Empty;
    public string ResumeText { get; set; } = string.Empty;
}
