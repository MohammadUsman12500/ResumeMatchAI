using System.Net.Http.Json;
using ResumeMatchAI.Api.DTOs;

namespace ResumeMatchAI.Api.Services;

public class AiMatchingService
{
    private readonly HttpClient _httpClient;

    public AiMatchingService(HttpClient httpClient)
    {
        _httpClient = httpClient;
    }

    public async Task<MatchResponseDto?> MatchResumeAsync(
        MatchRequestDto request)
    {
        var response = await _httpClient.PostAsJsonAsync(
            "/match",
            request);

        response.EnsureSuccessStatusCode();

        return await response.Content
            .ReadFromJsonAsync<MatchResponseDto>();
    }
}
