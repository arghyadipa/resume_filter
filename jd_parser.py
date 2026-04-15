"""Job Description parser: extracts structured requirements from JD text."""

import re
from config import SKILL_ALIASES
from skill_normalizer import deduplicate_skills


def _extract_jd_skills(text: str) -> list[str]:
    """Extract required skills and tools from job description."""
    skills = []
    text_lower = text.lower()

    # Scan for known skills/tools using word boundary matching
    for alias in SKILL_ALIASES:
        if re.search(rf"\b{re.escape(alias)}\b", text_lower):
            skills.append(alias)

    # Also look for skills in bullet-point requirement lists
    lines = text.split("\n")
    in_requirements = False
    for line in lines:
        stripped = line.strip().lower()

        # Detect requirement sections
        if re.search(
            r"(?i)(requirements?|qualifications?|must.have|skills?|what.you.(?:need|bring))",
            stripped,
        ):
            in_requirements = True
            continue

        if in_requirements and stripped:
            # Check if we've left the section
            if re.search(
                r"(?i)(benefits?|about\s+(?:us|the)|what\s+we\s+offer|responsibilities)",
                stripped,
            ):
                in_requirements = False
                continue

            # Extract terms from bullet points
            cleaned = re.sub(r"^[\s•\-\*\u2022\d.)+]+", "", stripped)
            # Look for skill-like phrases in parentheses — only include
            # if they map to a known skill alias
            paren_skills = re.findall(r"\(([^)]+)\)", cleaned)
            for ps in paren_skills:
                for part in re.split(r"[,/]", ps):
                    part = part.strip()
                    if part and part.lower() in SKILL_ALIASES:
                        skills.append(part)

    return deduplicate_skills(skills)


def _extract_experience_level(text: str) -> dict:
    """Extract required experience level from JD."""
    text_lower = text.lower()

    years_match = re.search(
        r"(\d+)\+?\s*(?:to\s*(\d+))?\s*years?\s+(?:of\s+)?(?:relevant\s+|professional\s+)?experience",
        text_lower,
    )

    level = "not specified"
    min_years = 0
    max_years = 0

    if years_match:
        min_years = int(years_match.group(1))
        max_years = int(years_match.group(2)) if years_match.group(2) else min_years

    # Infer level from keywords
    if re.search(r"\b(?:senior|sr\.?|lead|principal|staff)\b", text_lower):
        level = "senior"
    elif re.search(r"\b(?:mid[\s-]?level|intermediate)\b", text_lower):
        level = "mid-level"
    elif re.search(r"\b(?:junior|jr\.?|entry[\s-]?level|fresher|graduate)\b", text_lower):
        level = "junior"
    elif min_years >= 7:
        level = "senior"
    elif min_years >= 3:
        level = "mid-level"
    elif min_years >= 0 and years_match:
        level = "junior"

    return {
        "level": level,
        "min_years": min_years,
        "max_years": max_years,
    }


def _extract_responsibilities(text: str) -> list[str]:
    """Extract key responsibilities from JD."""
    responsibilities = []
    lines = text.split("\n")
    in_section = False

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        if re.search(
            r"(?i)(responsibilities|what\s+you.ll\s+do|role\s+description|key\s+duties|about\s+the\s+role)",
            stripped,
        ):
            in_section = True
            continue

        if in_section:
            # Check for section transition
            if re.search(
                r"(?i)(requirements?|qualifications?|skills?|benefits?|about\s+us|what\s+we\s+offer)",
                stripped,
            ) and len(stripped) < 60:
                in_section = False
                continue

            cleaned = re.sub(r"^[\s•\-\*\u2022\d.)+]+", "", stripped)
            if cleaned and len(cleaned) > 10:
                responsibilities.append(cleaned)

    return responsibilities


def _assess_technicality(text: str) -> float:
    """Assess how technically demanding the JD is (0.0 to 1.0)."""
    text_lower = text.lower()

    technical_indicators = [
        r"\balgorithm",
        r"\bdata\s+structure",
        r"\bsystem\s+design",
        r"\bdistributed\s+system",
        r"\bmicroservice",
        r"\bscalab",
        r"\blatency",
        r"\bthroughput",
        r"\boptimiz",
        r"\bcomplex",
        r"\barchitect",
        r"\bperformance",
        r"\bci/?cd",
        r"\bdevops",
        r"\binfrastructure",
        r"\bdeep\s+learning",
        r"\bmachine\s+learning",
        r"\bneural\s+network",
        r"\bcomputer\s+vision",
        r"\bnatural\s+language\s+processing",
        r"\bstatistic",
        r"\bmath",
    ]

    matches = sum(1 for p in technical_indicators if re.search(p, text_lower))
    return min(matches / 8.0, 1.0)


def parse_job_description(text: str) -> dict:
    """Parse job description into structured requirements.

    Returns dict with keys: skills, experience_level, responsibilities,
    technicality_score, full_text.
    """
    return {
        "skills": _extract_jd_skills(text),
        "experience_level": _extract_experience_level(text),
        "responsibilities": _extract_responsibilities(text),
        "technicality_score": _assess_technicality(text),
        "full_text": text,
    }
