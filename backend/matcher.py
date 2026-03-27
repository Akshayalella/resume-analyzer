from __future__ import annotations

import re
from collections import Counter


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "with",
    "will",
    "your",
    "you",
    "our",
    "we",
    "this",
    "their",
    "them",
    "using",
    "use",
    "into",
    "about",
}


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#]*", normalize_text(text))
    return [word for word in words if word not in STOPWORDS]


def extract_keywords(text: str, limit: int = 20) -> list[str]:
    counts = Counter(tokenize(text))
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [word for word, _ in ranked[:limit]]


def match_keywords(resume_text: str, job_description: str) -> dict[str, list[str]]:
    resume_tokens = set(tokenize(resume_text))
    job_keywords = extract_keywords(job_description, limit=25)

    matched = [keyword for keyword in job_keywords if keyword in resume_tokens]
    missing = [keyword for keyword in job_keywords if keyword not in resume_tokens]

    return {
        "matched_keywords": matched,
        "missing_keywords": missing,
        "job_keywords": job_keywords,
    }
