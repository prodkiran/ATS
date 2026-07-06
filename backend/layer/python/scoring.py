"""Lightweight ATS scoring engine — no ML dependencies, Lambda-friendly."""

import re
from collections import Counter

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "as", "is", "was", "are", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "may", "might", "must", "shall", "can", "need", "dare", "ought", "used",
    "this", "that", "these", "those", "i", "you", "he", "she", "it", "we", "they",
    "what", "which", "who", "whom", "whose", "where", "when", "why", "how",
    "all", "each", "every", "both", "few", "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "just", "also", "now", "here", "there", "then", "once", "about", "into",
    "through", "during", "before", "after", "above", "below", "between",
    "out", "off", "over", "under", "again", "further", "any", "our", "your",
    "their", "my", "his", "her", "its", "me", "him", "them", "us",
    "work", "working", "experience", "years", "year", "role", "position",
    "team", "company", "ability", "strong", "excellent", "good", "great",
    "required", "preferred", "plus", "including", "using", "use", "used",
}

SECTION_HEADERS = [
    "experience", "work experience", "professional experience", "employment",
    "education", "skills", "technical skills", "projects", "certifications",
    "summary", "objective", "profile", "achievements", "awards", "publications",
]

TECH_SKILLS = {
    "python", "java", "javascript", "typescript", "react", "angular", "vue",
    "node", "nodejs", "aws", "azure", "gcp", "docker", "kubernetes", "k8s",
    "terraform", "sql", "postgresql", "mysql", "mongodb", "redis", "kafka",
    "spark", "hadoop", "linux", "git", "ci/cd", "jenkins", "github actions",
    "lambda", "dynamodb", "s3", "api gateway", "microservices", "rest", "graphql",
    "fastapi", "flask", "django", "spring", "go", "golang", "rust", "c++", "c#",
    "machine learning", "deep learning", "nlp", "data science", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "agile", "scrum", "devops",
    "cloudformation", "sam", "serverless", "etl", "airflow", "snowflake",
    "tableau", "power bi", "elasticsearch", "rabbitmq", "grpc", "oauth",
    "html", "css", "sass", "webpack", "vite", "next.js", "express",
}


def tokenize(text: str) -> list[str]:
    """Extract lowercase word tokens, stripping trailing punctuation."""
    raw = re.findall(r"[a-zA-Z][a-zA-Z0-9+#./-]*", text.lower())
    return [t.rstrip(".,;:!?") for t in raw if t.rstrip(".,;:!?")]


def extract_keywords(text: str, min_len: int = 3) -> list[str]:
    tokens = tokenize(text)
    return [t for t in tokens if len(t) >= min_len and t not in STOP_WORDS]


def keyword_frequency(text: str) -> Counter:
    return Counter(extract_keywords(text))


def find_sections(text: str) -> dict[str, str]:
    """Split resume into sections based on common header patterns."""
    lines = text.split("\n")
    sections: dict[str, list[str]] = {"general": []}
    current = "general"

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        header_candidate = re.sub(r"[^a-zA-Z\s]", "", stripped).strip().lower()
        if header_candidate in SECTION_HEADERS or (
            len(stripped) < 40 and header_candidate in [h.title() for h in SECTION_HEADERS]
        ):
            current = header_candidate
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(stripped)

    return {k: "\n".join(v) for k, v in sections.items()}


def score_keyword_match(resume_text: str, job_description: str) -> dict:
    """Score how well resume keywords overlap with job description."""
    jd_keywords = keyword_frequency(job_description)
    resume_keywords = set(extract_keywords(resume_text))

    if not jd_keywords:
        return {"score": 50, "matched": [], "missing": [], "total_jd_keywords": 0}

    matched = []
    missing = []
    weighted_match = 0.0
    total_weight = 0.0

    for kw, freq in jd_keywords.most_common(50):
        weight = min(freq, 5)
        total_weight += weight
        if kw in resume_keywords:
            matched.append(kw)
            weighted_match += weight
        else:
            missing.append(kw)

    score = (weighted_match / total_weight * 100) if total_weight else 50
    return {
        "score": round(score, 1),
        "matched": matched[:20],
        "missing": missing[:15],
        "total_jd_keywords": len(jd_keywords),
    }


def score_skills(resume_text: str, job_description: str) -> dict:
    """Match technical skills between resume and job description."""
    resume_lower = resume_text.lower()
    jd_lower = job_description.lower()

    jd_skills = {s for s in TECH_SKILLS if s in jd_lower}
    if not jd_skills:
        jd_skills = {s for s in TECH_SKILLS if s in resume_lower}

    matched = [s for s in jd_skills if s in resume_lower]
    missing = [s for s in jd_skills if s not in resume_lower]

    score = (len(matched) / len(jd_skills) * 100) if jd_skills else 70
    return {
        "score": round(score, 1),
        "matched": matched,
        "missing": missing[:10],
        "total_required": len(jd_skills),
    }


def score_format(resume_text: str) -> dict:
    """Check ATS-friendly formatting signals."""
    checks = {}
    text_lower = resume_text.lower()

    checks["has_email"] = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text))
    checks["has_phone"] = bool(re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", resume_text))
    checks["has_linkedin"] = "linkedin" in text_lower
    checks["has_bullets"] = bool(re.search(r"[•\-\*]\s+\w", resume_text))
    checks["has_sections"] = sum(1 for h in SECTION_HEADERS if h in text_lower) >= 2
    checks["reasonable_length"] = 200 <= len(resume_text.split()) <= 1500
    checks["no_tables"] = "<table" not in text_lower and "|---|" not in resume_text

    passed = sum(checks.values())
    total = len(checks)
    issues = [k.replace("_", " ") for k, v in checks.items() if not v]

    return {
        "score": round(passed / total * 100, 1),
        "checks": checks,
        "issues": issues,
    }


def score_experience(resume_text: str, job_description: str) -> dict:
    """Score experience section relevance to job description."""
    sections = find_sections(resume_text)
    exp_keys = [k for k in sections if "experience" in k or "employment" in k]
    exp_text = " ".join(sections[k] for k in exp_keys) if exp_keys else resume_text

    jd_kw = set(extract_keywords(job_description))
    exp_kw = set(extract_keywords(exp_text))

    if not jd_kw:
        return {"score": 60, "overlap_count": 0, "highlights": []}

    overlap = jd_kw & exp_kw
    score = min(len(overlap) / max(len(jd_kw) * 0.3, 1) * 100, 100)
    highlights = list(overlap)[:10]

    return {
        "score": round(score, 1),
        "overlap_count": len(overlap),
        "highlights": highlights,
    }


def analyze_resume(resume_text: str, job_description: str) -> dict:
    """Run full ATS analysis and return composite score + breakdown."""
    kw = score_keyword_match(resume_text, job_description)
    skills = score_skills(resume_text, job_description)
    fmt = score_format(resume_text)
    exp = score_experience(resume_text, job_description)

    weights = {"keyword": 0.40, "skills": 0.25, "format": 0.20, "experience": 0.15}
    overall = (
        kw["score"] * weights["keyword"]
        + skills["score"] * weights["skills"]
        + fmt["score"] * weights["format"]
        + exp["score"] * weights["experience"]
    )

    if overall >= 80:
        verdict = "Excellent Match"
        color = "green"
    elif overall >= 60:
        verdict = "Good Match"
        color = "blue"
    elif overall >= 40:
        verdict = "Fair Match"
        color = "yellow"
    else:
        verdict = "Needs Improvement"
        color = "red"

    suggestions = []
    if kw["missing"]:
        suggestions.append(f"Add keywords: {', '.join(kw['missing'][:5])}")
    if skills["missing"]:
        suggestions.append(f"Highlight skills: {', '.join(skills['missing'][:5])}")
    if fmt["issues"]:
        suggestions.append(f"Fix formatting: {', '.join(fmt['issues'][:3])}")
    if exp["score"] < 50:
        suggestions.append("Tailor your experience section to mirror job requirements")

    return {
        "overall_score": round(overall, 1),
        "verdict": verdict,
        "verdict_color": color,
        "breakdown": {
            "keyword_match": kw,
            "skills_match": skills,
            "format_score": fmt,
            "experience_relevance": exp,
        },
        "suggestions": suggestions,
        "weights": weights,
    }
