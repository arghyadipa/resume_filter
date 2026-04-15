"""Suggestion engine: generates actionable improvement tips."""

import re


def generate_suggestions(
    matched_skills: list[str],
    missing_skills: list[str],
    partial_matches: list[str],
    resume_data: dict,
    jd_data: dict,
    experience_analysis: str,
    project_analysis: str,
    match_score: float,
) -> dict:
    """Generate improvement suggestions and ATS optimization tips.

    Returns dict with improvement_suggestions, ats_optimization_tips,
    and optional project_ideas.
    """
    improvement = []
    ats_tips = []

    # --- Missing skill suggestions ---
    if missing_skills:
        skill_list = ", ".join(missing_skills[:5])
        improvement.append(
            f"Add the following missing skills to your resume if you have experience "
            f"with them: {skill_list}."
        )

    # --- Partial match suggestions ---
    if partial_matches:
        improvement.append(
            "Strengthen partially matching skills by using the exact terminology "
            "from the job description. Closely related skills were detected but "
            "the wording didn't match precisely."
        )

    # --- Measurable achievements ---
    has_metrics = False
    for entry in resume_data.get("experience", []):
        for desc in entry.get("description", []):
            if re.search(r"\d+%|\d+x|reduced|increased|improved|saved|generated", desc.lower()):
                has_metrics = True
                break
        if has_metrics:
            break

    if not has_metrics:
        improvement.append(
            "Add measurable achievements to your experience descriptions "
            "(e.g., 'improved model accuracy by 20%', 'reduced latency by 40%', "
            "'managed team of 5 engineers')."
        )

    # --- Experience gap ---
    jd_level = jd_data.get("experience_level", {})
    if jd_level.get("level") == "senior" and match_score < 60:
        improvement.append(
            "This role requires senior-level experience. Emphasize leadership, "
            "mentorship, architecture decisions, and cross-functional collaboration."
        )

    # --- Weak projects ---
    if not resume_data.get("projects"):
        improvement.append(
            "Add a Projects section to demonstrate hands-on application of your skills. "
            "Side projects, open-source contributions, or hackathon entries all count."
        )

    # --- ATS optimization tips ---
    ats_tips.append(
        "Use exact keywords from the job description — ATS systems rely on "
        "keyword matching. Mirror the JD's phrasing where applicable."
    )

    if missing_skills:
        ats_tips.append(
            f"Include these JD keywords in your Skills section if applicable: "
            f"{', '.join(missing_skills[:5])}."
        )

    # Check for formatting issues
    full_text = resume_data.get("full_text", "")
    if re.search(r"[^\x00-\x7F]", full_text):
        ats_tips.append(
            "Remove special characters and non-ASCII symbols — some ATS parsers "
            "cannot process them correctly."
        )

    ats_tips.append(
        "Use standard section headings (Experience, Education, Skills, Projects) "
        "for maximum ATS compatibility."
    )

    ats_tips.append(
        "Save your resume as a single-column PDF with selectable text — avoid "
        "images, tables, or multi-column layouts that confuse ATS parsers."
    )

    # --- Project ideas for weak resumes ---
    project_ideas = []
    if match_score < 40:
        jd_skills = jd_data.get("skills", [])
        responsibilities = jd_data.get("responsibilities", [])

        if any(
            s.lower() in ("deep learning", "machine learning", "pytorch", "tensorflow")
            for s in jd_skills
        ):
            project_ideas.append(
                "Build an end-to-end ML pipeline: data collection → preprocessing → "
                "model training → evaluation → deployment using Flask/FastAPI."
            )
        if any(
            s.lower() in ("nlp", "transformers", "bert", "gpt", "llm")
            for s in jd_skills
        ):
            project_ideas.append(
                "Create a text classification or sentiment analysis tool using "
                "Hugging Face Transformers, with a simple web UI."
            )
        if any(
            s.lower() in ("cloud computing", "aws", "gcp", "azure", "docker", "kubernetes")
            for s in jd_skills
        ):
            project_ideas.append(
                "Containerize a web application with Docker, deploy it to a cloud "
                "provider, and set up CI/CD with GitHub Actions."
            )
        if any(
            s.lower() in ("react", "angular", "vue", "frontend development", "javascript")
            for s in jd_skills
        ):
            project_ideas.append(
                "Build a responsive full-stack web application with a modern "
                "frontend framework and REST API backend."
            )

        # Generic fallback
        if not project_ideas:
            project_ideas.append(
                "Build a portfolio project that demonstrates the core skills "
                "listed in the job description, with clean documentation and "
                "a live demo."
            )
            project_ideas.append(
                "Contribute to an open-source project in the same domain as "
                "the target role to build credibility."
            )

        project_ideas = project_ideas[:3]

    result = {
        "improvement_suggestions": improvement,
        "ats_optimization_tips": ats_tips,
    }

    if project_ideas:
        result["project_ideas"] = project_ideas

    return result
