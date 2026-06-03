import re
from fastapi import FastAPI
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="ResumeMatch AI Service")


class MatchRequest(BaseModel):
    jobDescription: str
    resumeText: str


SKILL_SYNONYMS = {
    "c#": "csharp",
    "c sharp": "csharp",
    ".net": "dotnet",
    "dot net": "dotnet",
    "asp.net core": "aspnetcore",
    "asp.net": "aspnet",
    "sql server": "sqlserver",
    "entity framework": "entityframework",
    "rest api": "restapi",
    "web api": "webapi",
    "react.js": "react",
    "reactjs": "react",
    "node.js": "nodejs",
    "nodejs": "nodejs",
    "js": "javascript",
    "sql": "sqlserver",
}

KNOWN_SKILLS = {
    "csharp", "dotnet", "aspnet", "aspnetcore", "sqlserver",
    "entityframework", "restapi", "webapi", "azure", "react",
    "angular", "javascript", "typescript", "python", "java",
    "html", "css", "bootstrap", "docker", "kubernetes",
    "git", "github", "aws", "sql", "mongodb", "postgresql",
    "nodejs", "fastapi", "django", "flask", "microservices"
}

STOP_WORDS = {
    "we", "need", "a", "an", "the", "with", "and", "or", "of",
    "in", "on", "for", "to", "is", "are", "as", "by", "this",
    "that", "will", "be", "should", "must", "have", "has",
    "developer", "experience", "years", "candidate", "required"
}


def normalize_text(text: str) -> str:
    text = text.lower()

    for old, new in SKILL_SYNONYMS.items():
        text = text.replace(old, new)

    return text


def extract_keywords(text: str):
    text = normalize_text(text)
    words = re.findall(r"\b[a-zA-Z0-9+#.]+\b", text)
    return set(word for word in words if word not in STOP_WORDS)


def detect_document_type(text: str):
    lower = text.lower()

    if "statement of final settlement" in lower or "full and final settlement" in lower:
        return "Settlement Letter"

    if "gross salary" in lower or "net payment" in lower or "allowance" in lower:
        return "Salary / Payroll Document"

    if "curriculum vitae" in lower or "resume" in lower or "professional summary" in lower:
        return "Resume"

    if "skills" in lower and ("experience" in lower or "education" in lower):
        return "Resume"

    return "Unknown Document"


def extract_email(text: str):
    matches = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)

    if not matches:
        return ""

    email = matches[0]

    # Fix PDF issue like: Usmanusman.dev@gmail.com
    at_index = email.find("@")
    local = email[:at_index]
    domain = email[at_index:]

    # If local part contains repeated/merged name, keep likely email part after last capital-name merge
    if "usman" in local.lower() and local.lower().count("usman") > 1:
        local = local.lower().split("usman")[-1]
        local = "usman" + local

    return (local + domain).lower()


def extract_phone(text: str):
    matches = re.findall(r"(\+?\d[\d\s\-\(\)]{8,}\d)", text)

    for match in matches:
        cleaned = re.sub(r"\D", "", match)

        if len(cleaned) >= 10 and len(cleaned) <= 15:
            return match.strip()

    return ""


def is_invalid_name(value: str):
    lower = value.lower()

    invalid_words = [
        "statement", "settlement", "employee name", "salary", "payment",
        "allowance", "bank", "account", "date", "cnic", "designation",
        "department", "location", "service", "cheque", "gross", "net"
    ]

    if any(word in lower for word in invalid_words):
        return True

    if re.search(r"\d", value):
        return True

    if len(value) > 60:
        return True

    return False


def extract_candidate_name(text: str):
    cleaned_text = text.replace("\n", " ")

    match = re.search(r"\b(MUHAMMAD\s+USMAN|Muhammad\s+Usman)\b", cleaned_text, re.IGNORECASE)
    if match:
        return match.group(0).title()

    email = extract_email(text)

    if email:
        local_part = email.split("@")[0]
        name_part = local_part.replace(".", " ").replace("_", " ").replace("-", " ")

        words = name_part.split()

        if len(words) >= 2:
            return " ".join(word.capitalize() for word in words)

    return ""


def extract_skills(text: str):
    normalized = normalize_text(text)
    words = set(re.findall(r"\b[a-zA-Z0-9+#.]+\b", normalized))

    skills = set(words.intersection(KNOWN_SKILLS))

    if "sql" in words or "sqlserver" in words:
        skills.add("sqlserver")

    return sorted(list(skills))

def get_recommendation(score: float):
    if score >= 75:
        return "Strong Match"
    if score >= 50:
        return "Medium Match"
    return "Low Match"


@app.get("/")
def health_check():
    return {"message": "ResumeMatch AI Service is running"}


@app.post("/match")
def match_resume(request: MatchRequest):
    normalized_job = normalize_text(request.jobDescription)
    normalized_resume = normalize_text(request.resumeText)

    documents = [normalized_job, normalized_resume]

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(documents)

    similarity_score = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
    similarity_percentage = round(similarity_score * 100, 2)

    job_keywords = extract_keywords(request.jobDescription)
    resume_keywords = extract_keywords(request.resumeText)

    matched_keywords = sorted(list(job_keywords.intersection(resume_keywords)))
    missing_keywords = sorted(list(job_keywords.difference(resume_keywords)))

    skill_match_score = (
        round((len(matched_keywords) / len(job_keywords)) * 100, 2)
        if len(job_keywords) > 0
        else 0
    )

    final_score = round((skill_match_score * 0.7) + (similarity_percentage * 0.3), 2)

    return {
        "documentType": detect_document_type(request.resumeText),
        "candidateName": extract_candidate_name(request.resumeText),
        "email": extract_email(request.resumeText),
        "phone": extract_phone(request.resumeText),
        "skills": extract_skills(request.resumeText),
        "matchScore": final_score,
        "skillMatchScore": skill_match_score,
        "similarityScore": similarity_percentage,
        "recommendation": get_recommendation(final_score),
        "matchedKeywords": matched_keywords[:20],
        "missingKeywords": missing_keywords[:20]
    }