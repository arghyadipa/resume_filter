"""Resume parser: extracts structured sections from resume text."""

import re
from config import RESUME_SECTION_PATTERNS, SKILL_ALIASES
from skill_normalizer import deduplicate_skills


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract raw text from a PDF file."""
    from PyPDF2 import PdfReader

    reader = PdfReader(pdf_path)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages)


def _find_section_boundaries(text: str) -> list[tuple[str, int, int]]:
    """Identify section boundaries in the resume text.

    Returns list of (section_name, start_pos, end_pos).
    """
    lines = text.split("\n")
    sections: list[tuple[str, int]] = []

    current_pos = 0
    for line in lines:
        stripped = line.strip()
        if not stripped:
            current_pos += len(line) + 1
            continue

        for section_name, patterns in RESUME_SECTION_PATTERNS.items():
            for pattern in patterns:
                # Match lines that are primarily section headers (short lines)
                if len(stripped) < 60 and re.search(pattern, stripped):
                    sections.append((section_name, current_pos))
                    break
            else:
                continue
            break

        current_pos += len(line) + 1

    # Build boundaries with end positions
    boundaries = []
    for i, (name, start) in enumerate(sections):
        end = sections[i + 1][1] if i + 1 < len(sections) else len(text)
        boundaries.append((name, start, end))

    return boundaries


def _extract_skills_from_text(text: str) -> list[str]:
    """Extract individual skills from a skills section or full text."""
    skills = []

    # Try comma/pipe/semicolon separated lists
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Remove bullet points and list markers
        line = re.sub(r"^[\s•\-\*\u2022\u2023\u25E6\u2043\u2219]+", "", line)

        # Split on common delimiters
        if re.search(r"[,;|]", line):
            parts = re.split(r"[,;|]", line)
            for part in parts:
                part = part.strip()
                if part and len(part) < 50:
                    skills.append(part)
        elif len(line) < 50:
            skills.append(line)

    # Also scan for known skills in the text
    text_lower = text.lower()
    for alias in SKILL_ALIASES:
        if alias in text_lower:
            skills.append(alias)

    return deduplicate_skills(skills)


def _extract_experience_entries(text: str) -> list[dict]:
    """Extract work experience entries from experience section text."""
    entries = []
    # Pattern: role/title lines often have dates
    date_pattern = re.compile(
        r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[\s,]*\d{4}"
        r"|(?:19|20)\d{2})"
        r"\s*[-–—to]+\s*"
        r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[\s,]*\d{4}"
        r"|(?:19|20)\d{2}|present|current)",
        re.IGNORECASE,
    )

    lines = text.split("\n")
    current_entry: dict | None = None

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        date_match = date_pattern.search(stripped)
        if date_match:
            if current_entry:
                entries.append(current_entry)
            current_entry = {
                "title_line": stripped,
                "start_date": date_match.group(1),
                "end_date": date_match.group(2),
                "description": [],
            }
        elif current_entry is not None:
            # Bullet points or description lines
            cleaned = re.sub(r"^[\s•\-\*\u2022]+", "", stripped)
            if cleaned:
                current_entry["description"].append(cleaned)
        else:
            # Before first dated entry — might be a title
            if current_entry is None and len(stripped) < 100:
                current_entry = {
                    "title_line": stripped,
                    "start_date": "",
                    "end_date": "",
                    "description": [],
                }

    if current_entry:
        entries.append(current_entry)

    return entries


def _extract_project_entries(text: str) -> list[dict]:
    """Extract project entries from project section text."""
    entries = []
    lines = text.split("\n")
    current_project: dict | None = None

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Lines that look like project titles (short, possibly bold/capitalized)
        is_bullet = bool(re.match(r"^[\s•\-\*\u2022]+", line))

        if not is_bullet and len(stripped) < 80 and not stripped.endswith("."):
            if current_project:
                entries.append(current_project)
            current_project = {"title": stripped, "description": []}
        elif current_project is not None:
            cleaned = re.sub(r"^[\s•\-\*\u2022]+", "", stripped)
            if cleaned:
                current_project["description"].append(cleaned)

    if current_project:
        entries.append(current_project)

    return entries


def _extract_education(text: str) -> list[dict]:
    """Extract education entries."""
    entries = []
    lines = text.split("\n")
    current: dict | None = None

    degree_pattern = re.compile(
        r"(?i)(b\.?s\.?|m\.?s\.?|ph\.?d|bachelor|master|mba|associate|diploma"
        r"|b\.?tech|m\.?tech|b\.?e\.?|m\.?e\.?|b\.?sc|m\.?sc)",
    )

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        if degree_pattern.search(stripped) or (
            len(stripped) < 100 and not stripped.startswith(("•", "-", "*"))
        ):
            if current:
                entries.append(current)
            current = {"title": stripped, "details": []}
        elif current is not None:
            cleaned = re.sub(r"^[\s•\-\*\u2022]+", "", stripped)
            if cleaned:
                current["details"].append(cleaned)

    if current:
        entries.append(current)

    return entries


def parse_resume(text: str) -> dict:
    """Parse resume text into structured sections.

    Returns dict with keys: skills, experience, projects, education, full_text.
    """
    boundaries = _find_section_boundaries(text)

    result = {
        "skills": [],
        "experience": [],
        "projects": [],
        "education": [],
        "full_text": text,
    }

    seen_sections: set[str] = set()
    for section_name, start, end in boundaries:
        # Skip duplicate section detections (keep only the first occurrence)
        if section_name in seen_sections:
            continue
        seen_sections.add(section_name)

        section_text = text[start:end]
        # Remove the header line itself
        header_end = section_text.find("\n")
        if header_end > 0:
            section_text = section_text[header_end + 1 :]

        if section_name == "skills":
            result["skills"] = _extract_skills_from_text(section_text)
        elif section_name == "experience":
            result["experience"] = _extract_experience_entries(section_text)
        elif section_name == "projects":
            result["projects"] = _extract_project_entries(section_text)
        elif section_name == "education":
            result["education"] = _extract_education(section_text)

    # If no skills section found, extract from full text
    if not result["skills"]:
        result["skills"] = _extract_skills_from_text(text)

    return result
