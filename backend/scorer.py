from __future__ import annotations

import re
from collections import Counter

COMMON_SKILLS = {
    "react", "javascript", "typescript", "html", "css", "python", "flask", "django",
    "sql", "mysql", "postgresql", "mongodb", "node", "nodejs", "express", "java",
    "git", "github", "rest", "api", "apis", "responsive", "testing", "debugging",
    "docker", "aws", "azure", "firebase", "bootstrap", "tailwind", "figma", "excel",
    "communication", "leadership", "problem", "solving", "selenium", "analysis", "analytics",
    "reporting"
}

ACTION_VERBS = {
    "built", "created", "developed", "implemented", "designed", "improved", "optimized",
    "managed", "led", "launched", "delivered", "automated", "analyzed", "collaborated"
}

SECTION_PATTERNS = {
    "summary": r"(?mi)^\s*(summary|profile|objective)\s*$",
    "skills": r"(?mi)^\s*skills?\s*$",
    "experience": r"(?mi)^\s*(experience|work experience|employment|internship|professional experience)\s*$",
    "projects": r"(?mi)^\s*projects?\s*$",
    "education": r"(?mi)^\s*education\s*$",
}

JOB_ROLE_KEYWORDS = {
    "Frontend Developer": {"react", "javascript", "html", "css", "responsive", "figma", "tailwind"},
    "Backend Python Developer": {"python", "flask", "django", "sql", "api", "apis", "docker", "aws"},
    "Full Stack Developer": {"react", "javascript", "python", "flask", "sql", "api", "git"},
    "Data Analyst": {"python", "sql", "excel", "analysis", "analytics", "reporting"},
    "QA Engineer": {"testing", "automation", "debugging", "api", "apis", "selenium"},
}

EMAIL_PATTERN = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
PHONE_PATTERN = r"(?:\+?\d{1,3}[\s\-()]*)?(?:\d[\s\-()]*){10,}"
LINKEDIN_PATTERN = r"linkedin(?:\.com)?[/\w\-]*"
GITHUB_PATTERN = r"github(?:\.com)?[/\w\-]*"
PORTFOLIO_PATTERN = r"(?:https?://)?(?:www\.)?[A-Za-z0-9-]+\.[A-Za-z]{2,}(?:/[\w\-./?%&=]*)?"


def tokenize(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", text.lower()).strip()
    return re.findall(r"[a-zA-Z][a-zA-Z0-9+#]*", normalized)


def detect_skills(tokens: list[str]) -> list[str]:
    counts = Counter(token for token in tokens if token in COMMON_SKILLS)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [skill for skill, _ in ranked]


def detect_contacts(text: str) -> dict:
    lowered = text.lower()
    has_email = re.search(EMAIL_PATTERN, text) is not None
    has_phone = re.search(PHONE_PATTERN, text) is not None
    has_linkedin = re.search(LINKEDIN_PATTERN, lowered) is not None
    has_github = re.search(GITHUB_PATTERN, lowered) is not None
    portfolio_match = re.findall(PORTFOLIO_PATTERN, lowered)
    has_portfolio = any(
        "linkedin" not in item and "github" not in item and "gmail" not in item and "yahoo" not in item and "outlook" not in item
        for item in portfolio_match
    )
    return {
        "has_email": has_email,
        "has_phone": has_phone,
        "has_linkedin": has_linkedin,
        "has_github": has_github,
        "has_portfolio": has_portfolio,
        "has_profile_link": has_linkedin or has_github or has_portfolio,
    }


def build_category(key: str, label: str, score: int, issues: list[str], highlights: list[str], explanation: str) -> dict:
    return {
        "key": key,
        "label": label,
        "score": max(0, min(score, 100)),
        "issues": issues,
        "issue_count": len(issues),
        "highlights": highlights,
        "explanation": explanation,
    }


def infer_section_presence(section: str, text: str, tokens: list[str], detected_skills: list[str]) -> bool:
    if re.search(SECTION_PATTERNS[section], text):
        return True

    token_set = set(tokens)
    if section == "summary":
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return len(lines) >= 2 and len(lines[1].split()) >= 3
    if section == "skills":
        return len(detected_skills) >= 4
    if section == "projects":
        return any(word in token_set for word in ["project", "projects", "built", "developed", "created"])
    if section == "education":
        return any(word in token_set for word in ["bachelor", "master", "university", "college", "education"])
    if section == "experience":
        return any(word in token_set for word in ["experience", "intern", "developer", "engineer", "worked"])
    return False


def analyze_parse_rate(text: str, contacts: dict) -> dict:
    issues = []
    highlights = []
    score = 100
    if not text.strip():
        issues.append("No readable text was extracted from the uploaded resume.")
        score = 0
    else:
        highlights.append("Resume text was extracted successfully.")
    if not contacts["has_email"]:
        issues.append("Email is missing from the top contact block.")
        score -= 10
    else:
        highlights.append("Email is present for recruiter contact.")
    if not contacts["has_phone"]:
        issues.append("Phone number is missing or not easy to detect.")
        score -= 10
    else:
        highlights.append("Phone number is present.")
    if contacts["has_linkedin"]:
        highlights.append("LinkedIn profile detected.")
    if contacts["has_github"]:
        highlights.append("GitHub profile detected.")
    if contacts["has_portfolio"]:
        highlights.append("Portfolio or personal website detected.")
    if not contacts["has_profile_link"]:
        issues.append("LinkedIn, GitHub, or portfolio link is missing or not easy to detect.")
        score -= 10
    return build_category("parse_rate", "ATS Parse Rate", score, issues, highlights, "Checks whether core contact details and readable resume text are easy for an ATS to extract.")


def analyze_quantifying_impact(text: str) -> dict:
    issues = []
    highlights = []
    metrics = len(re.findall(r"\b\d+%|\b\d+\+|\b\d+\b", text))
    bullet_lines = [line.strip().lower() for line in text.splitlines() if line.strip().startswith("-")]
    bullet_verbs = sum(1 for line in bullet_lines if any(line.startswith(f"- {verb}") for verb in ACTION_VERBS))
    score = min(100, metrics * 20 + bullet_verbs * 15)
    if metrics == 0:
        issues.append("Add numbers, percentages, or outcomes to show measurable impact.")
    else:
        highlights.append(f"Found {metrics} quantified result references.")
    if bullet_lines and bullet_verbs == 0:
        issues.append("Use more action verbs at the start of experience or project bullets.")
    elif bullet_verbs > 0:
        highlights.append("Uses action-oriented language in project or experience bullets.")
    return build_category("impact", "Quantifying Impact", score, issues, highlights, "Measures whether the resume proves results with numbers and strong action-driven statements.")


def analyze_repetition(tokens: list[str]) -> dict:
    issues = []
    highlights = []
    filtered = [token for token in tokens if len(token) > 4]
    counts = Counter(filtered)
    repeated = [word for word, count in counts.items() if count >= 6][:5]
    score = 100
    if repeated:
        issues.append("Repeated terms reduce variety: " + ", ".join(repeated))
        score -= min(40, len(repeated) * 10)
    else:
        highlights.append("Language variety looks reasonably balanced.")
    return build_category("repetition", "Repetition", score, issues, highlights, "Flags overused terms that can make the resume look repetitive or keyword-stuffed.")


def analyze_spelling_grammar(text: str) -> dict:
    issues = []
    highlights = []
    score = 100
    if re.search(r" {4,}", text):
        issues.append("Large spacing gaps were detected in the extracted text and may affect ATS readability.")
        score -= 8
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    lowercase_starts = sum(1 for line in lines if not line.lstrip().startswith("-") and line.lstrip() and line.lstrip()[0].islower())
    if lowercase_starts >= 5:
        issues.append("Several lines start with lowercase letters, which may hurt polish.")
        score -= 12
    if not issues:
        highlights.append("No obvious formatting or grammar-pattern issues were detected.")
    return build_category("grammar", "Spelling & Grammar", score, issues, highlights, "Runs lightweight formatting and grammar-pattern checks. It is heuristic, not a full grammar engine.")


def analyze_sections(text: str, tokens: list[str], detected_skills: list[str]) -> dict:
    issues = []
    highlights = []
    found = []
    for section in SECTION_PATTERNS:
        if infer_section_presence(section, text, tokens, detected_skills):
            found.append(section)
        else:
            issues.append(f"Missing clear {section} heading.")
    score = round((len(found) / len(SECTION_PATTERNS)) * 100)
    if found:
        highlights.append("Detected sections: " + ", ".join(found))
    return build_category("sections", "Sections", score, issues, highlights, "Checks whether common ATS-friendly resume sections are clearly labeled or strongly implied.")


def analyze_ats_essentials(tokens: list[str], detected_skills: list[str], contacts: dict) -> dict:
    issues = []
    highlights = []
    score = 0
    if contacts["has_email"]:
        score += 12
        highlights.append("Email detected.")
    if contacts["has_phone"]:
        score += 12
        highlights.append("Phone number detected.")
    if contacts["has_profile_link"]:
        score += 11
        highlights.append("LinkedIn, GitHub, or portfolio link detected.")
    if len(detected_skills) >= 6:
        score += 30
        highlights.append("Strong skill coverage detected.")
    elif detected_skills:
        score += 18
        issues.append("Add a broader technical skills section.")
    else:
        issues.append("Add a dedicated skills section.")
    word_count = len(tokens)
    if 250 <= word_count <= 900:
        score += 35
        highlights.append("Resume length is ATS-friendly.")
    elif word_count < 250:
        issues.append("Resume is too short; add more project and experience detail.")
    else:
        issues.append("Resume may be too long for a first screening pass.")
    return build_category("ats_essentials", "ATS Essentials", score, issues, highlights, "Summarizes baseline ATS readiness: contact details, profile links, skills coverage, and usable resume length.")


def recommend_job_roles(detected_skills: list[str]) -> list[dict]:
    skill_set = set(detected_skills)
    recommendations = []
    for role, keywords in JOB_ROLE_KEYWORDS.items():
        overlap = sorted(skill_set.intersection(keywords))
        if overlap:
            recommendations.append({"role": role, "match_score": round((len(overlap) / len(keywords)) * 100), "matched_skills": overlap})
    recommendations.sort(key=lambda item: (-item["match_score"], item["role"]))
    return recommendations[:3] or [{"role": "General Software Intern", "match_score": 40, "matched_skills": detected_skills[:5]}]


def dedupe_keep_order(items: list[str]) -> list[str]:
    seen = set()
    result = []
    for item in items:
        normalized = item.lower().strip()
        if normalized not in seen:
            seen.add(normalized)
            result.append(item)
    return result


def normalize_recommendations(items: list[str]) -> list[str]:
    merged = []
    if any("email" in item.lower() for item in items):
        merged.append("Add a detectable email address near the top of the resume.")
    if any("phone" in item.lower() for item in items):
        merged.append("Add a detectable phone number near the top of the resume.")
    if any("linkedin" in item.lower() or "github" in item.lower() or "portfolio" in item.lower() for item in items):
        merged.append("Add a detectable LinkedIn, GitHub, or portfolio link near the header.")
    for item in items:
        lowered = item.lower()
        if "email" in lowered or "phone" in lowered or "linkedin" in lowered or "github" in lowered or "portfolio" in lowered:
            continue
        merged.append(item)
    return dedupe_keep_order(merged)


def analyze_resume(resume_text: str) -> dict:
    tokens = tokenize(resume_text)
    detected_skills = detect_skills(tokens)
    contacts = detect_contacts(resume_text)
    categories = [
        analyze_parse_rate(resume_text, contacts),
        analyze_quantifying_impact(resume_text),
        analyze_repetition(tokens),
        analyze_spelling_grammar(resume_text),
        analyze_sections(resume_text, tokens, detected_skills),
        analyze_ats_essentials(tokens, detected_skills, contacts),
    ]
    ats_score = round(sum(item["score"] for item in categories) / len(categories)) if categories else 0
    total_issues = sum(item["issue_count"] for item in categories)
    raw_changes = [issue for category in categories for issue in category["issues"]]
    recommended_changes = normalize_recommendations(raw_changes)[:10]
    if ats_score >= 85:
        summary = "Great ATS baseline. Only minor refinements are needed."
    elif ats_score >= 65:
        summary = "Good start, but a few ATS issues are still holding the resume back."
    else:
        summary = "The resume needs stronger ATS structure and content signals before applying widely."
    strengths = dedupe_keep_order([item for category in categories for item in category["highlights"]])[:8]
    return {
        "ats_score": ats_score,
        "total_issues": total_issues,
        "summary": summary,
        "detected_skills": detected_skills,
        "strengths": strengths,
        "recommended_changes": recommended_changes,
        "recommended_roles": recommend_job_roles(detected_skills),
        "categories": categories,
        "contacts_detected": contacts,
    }
