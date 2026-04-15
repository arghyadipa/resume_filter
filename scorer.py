"""Scoring system: computes weighted match score."""

from config import SKILL_WEIGHT, EXPERIENCE_WEIGHT, PROJECT_WEIGHT


def compute_match_score(
    skill_score: float,
    experience_score: float,
    project_score: float,
    technicality: float = 0.0,
) -> float:
    """Compute overall match score with configurable weights.

    Args:
        skill_score: Skill match score (0-100).
        experience_score: Experience relevance score (0-100).
        project_score: Project relevance score (0-100).
        technicality: JD technicality level (0.0-1.0).
            Higher technicality increases strictness (applies a penalty
            for low sub-scores).

    Returns:
        Weighted match score (0-100).
    """
    raw_score = (
        SKILL_WEIGHT * skill_score
        + EXPERIENCE_WEIGHT * experience_score
        + PROJECT_WEIGHT * project_score
    )

    # Apply strictness penalty for highly technical JDs
    if technicality > 0.6:
        # Penalize if any dimension is very weak
        min_component = min(skill_score, experience_score, project_score)
        if min_component < 20:
            penalty = (technicality - 0.6) * 15  # up to ~6 points penalty
            raw_score = max(0, raw_score - penalty)

    return round(min(raw_score, 100.0), 1)
