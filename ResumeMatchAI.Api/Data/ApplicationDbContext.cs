using Microsoft.EntityFrameworkCore;
using ResumeMatchAI.Api.Entities;

namespace ResumeMatchAI.Api.Data;

public class ApplicationDbContext : DbContext
{
    public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
        : base(options)
    {
    }

    public DbSet<Candidate> Candidates => Set<Candidate>();
}
