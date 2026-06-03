namespace ResumeMatchAI.Api.Entities;

public class Candidate
{
    public int Id { get; set; }

    public string CandidateName { get; set; } = string.Empty;

    public string Email { get; set; } = string.Empty;

    public string Phone { get; set; } = string.Empty;

    public string Skills { get; set; } = string.Empty;

    public double MatchScore { get; set; }

    public double SkillMatchScore { get; set; }

    public double SimilarityScore { get; set; }

    public string Recommendation { get; set; } = string.Empty;

    public string ResumeFileName { get; set; } = string.Empty;

    public DateTime UploadedAt { get; set; } = DateTime.UtcNow;
}
