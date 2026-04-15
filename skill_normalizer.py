"""Skill normalization utilities."""

from config import SKILL_ALIASES


def normalize_skill(skill: str) -> str:
    """Normalize a skill name to its canonical form.

    Returns the canonical group name if found in SKILL_ALIASES,
    otherwise returns the original skill with title casing.
    """
    key = skill.strip().lower()
    return SKILL_ALIASES.get(key, skill.strip().title())


def get_canonical_skills(skills: list[str]) -> dict[str, list[str]]:
    """Group raw skills by their canonical names.

    Returns a dict mapping canonical skill -> list of original skill variants.
    """
    groups: dict[str, list[str]] = {}
    for skill in skills:
        canonical = normalize_skill(skill)
        groups.setdefault(canonical, []).append(skill.strip())
    return groups


def deduplicate_skills(skills: list[str]) -> list[str]:
    """Deduplicate skills, preferring original names but removing semantic duplicates."""
    seen_canonical: dict[str, str] = {}
    result = []
    for skill in skills:
        canonical = normalize_skill(skill)
        if canonical not in seen_canonical:
            seen_canonical[canonical] = skill.strip()
            result.append(skill.strip())
    return result
