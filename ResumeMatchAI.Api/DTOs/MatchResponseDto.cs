namespace ResumeMatchAI.Api.DTOs;

public class MatchResponseDto
{
    public string CandidateName { get; set; } = string.Empty;

    public string Email { get; set; } = string.Empty;

    public string Phone { get; set; } = string.Empty;

    public List<string> Skills { get; set; } = new();

    public double MatchScore { get; set; }

    public double SkillMatchScore { get; set; }

    public double SimilarityScore { get; set; }

    public string Recommendation { get; set; } = string.Empty;

    public List<string> MatchedKeywords { get; set; } = new();

    public List<string> MissingKeywords { get; set; } = new();
}
