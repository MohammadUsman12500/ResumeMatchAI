using Microsoft.AspNetCore.Mvc;
using ResumeMatchAI.Api.Data;
using ResumeMatchAI.Api.DTOs;
using ResumeMatchAI.Api.Entities;
using ResumeMatchAI.Api.Services;

namespace ResumeMatchAI.Api.Controllers;

[ApiController]
[Route("api/[controller]")]
public class ResumeController : ControllerBase
{
    private readonly AiMatchingService _aiService;
    private readonly PdfTextExtractionService _pdfService;
    private readonly ApplicationDbContext _dbContext;

    public ResumeController(
        AiMatchingService aiService,
        PdfTextExtractionService pdfService,
        ApplicationDbContext dbContext)
    {
        _aiService = aiService;
        _pdfService = pdfService;
        _dbContext = dbContext;
    }

    [HttpPost("match")]
    public async Task<IActionResult> Match([FromBody] MatchRequestDto request)
    {
        var result = await _aiService.MatchResumeAsync(request);
        return Ok(result);
    }

    [HttpPost("upload-match")]
    [Consumes("multipart/form-data")]
    public async Task<IActionResult> UploadAndMatch([FromForm] UploadResumeRequestDto request)
    {
        if (request.ResumeFile == null || request.ResumeFile.Length == 0)
            return BadRequest("Resume file is required.");

        if (!request.ResumeFile.FileName.EndsWith(".pdf", StringComparison.OrdinalIgnoreCase))
            return BadRequest("Only PDF files are supported for now.");

        var resumeText = _pdfService.ExtractText(request.ResumeFile);

        var matchRequest = new MatchRequestDto
        {
            JobDescription = request.JobDescription,
            ResumeText = resumeText
        };

        var result = await _aiService.MatchResumeAsync(matchRequest);

        if (result != null)
        {
            var candidate = new Candidate
            {
                CandidateName = result.CandidateName,
                Email = result.Email,
                Phone = result.Phone,
                Skills = string.Join(", ", result.Skills),
                MatchScore = result.MatchScore,
                SkillMatchScore = result.SkillMatchScore,
                SimilarityScore = result.SimilarityScore,
                Recommendation = result.Recommendation,
                ResumeFileName = request.ResumeFile.FileName,
                UploadedAt = DateTime.UtcNow
            };

            _dbContext.Candidates.Add(candidate);
            await _dbContext.SaveChangesAsync();
        }

        return Ok(result);
    }

    [HttpGet("candidates")]
    public IActionResult GetCandidates()
    {
        var candidates = _dbContext.Candidates
            .OrderByDescending(x => x.MatchScore)
            .ToList();

        return Ok(candidates);
    }
}
