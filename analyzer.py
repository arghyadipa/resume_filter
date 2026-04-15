"""Main analyzer orchestrator: ties all modules together."""

import json

from resume_parser import parse_resume, extract_text_from_pdf
from jd_parser import parse_job_description
from semantic_matcher import SemanticMatcher
from scorer import compute_match_score
from suggestion_engine import generate_suggestions


class ResumeAnalyzer:
    """AI Resume Analyzer Agent — evaluates resumes against job descriptions."""

    def __init__(self):
        self._matcher = SemanticMatcher()

    def analyze(
        self,
        resume_text: str,
        jd_text: str,
    ) -> dict:
        """Run full analysis of resume against job description.

        Args:
            resume_text: Plain text content of the resume.
            jd_text: Plain text content of the job description.

        Returns:
            Analysis result dict matching the specified JSON output format.
        """
        # 1. Parse inputs
        resume_data = parse_resume(resume_text)
        jd_data = parse_job_description(jd_text)

        # 2. Semantic skill matching
        skill_result = self._matcher.match_skills(
            resume_data["skills"],
            jd_data["skills"],
        )

        # 3. Experience matching
        exp_result = self._matcher.match_experience(
            resume_data["experience"],
            jd_data["responsibilities"],
            jd_data["full_text"],
        )

        # 4. Project matching
        proj_result = self._matcher.match_projects(
            resume_data["projects"],
            jd_data["full_text"],
        )

        # 5. Compute overall score
        match_score = compute_match_score(
            skill_score=skill_result["skill_match_score"],
            experience_score=exp_result["score"],
            project_score=proj_result["score"],
            technicality=jd_data["technicality_score"],
        )

        # 6. Generate suggestions
        suggestion_result = generate_suggestions(
            matched_skills=skill_result["matched_skills"],
            missing_skills=skill_result["missing_skills"],
            partial_matches=skill_result["partial_matches"],
            resume_data=resume_data,
            jd_data=jd_data,
            experience_analysis=exp_result["analysis"],
            project_analysis=proj_result["analysis"],
            match_score=match_score,
        )

        # 7. Build output
        output = {
            "match_score": match_score,
            "matched_skills": skill_result["matched_skills"],
            "missing_skills": skill_result["missing_skills"],
            "partial_matches": skill_result["partial_matches"],
            "experience_analysis": exp_result["analysis"],
            "project_analysis": proj_result["analysis"],
            "improvement_suggestions": suggestion_result["improvement_suggestions"],
            "ats_optimization_tips": suggestion_result["ats_optimization_tips"],
        }

        # Include project ideas if resume is weak
        if "project_ideas" in suggestion_result:
            output["suggested_project_ideas"] = suggestion_result["project_ideas"]

        return output

    def analyze_from_pdf(
        self,
        resume_pdf_path: str,
        jd_text: str,
    ) -> dict:
        """Analyze a PDF resume against a job description.

        Args:
            resume_pdf_path: Path to the resume PDF file.
            jd_text: Plain text content of the job description.

        Returns:
            Analysis result dict.
        """
        resume_text = extract_text_from_pdf(resume_pdf_path)
        return self.analyze(resume_text, jd_text)

    def analyze_to_json(
        self,
        resume_text: str,
        jd_text: str,
        indent: int = 2,
    ) -> str:
        """Run analysis and return result as a JSON string.

        Args:
            resume_text: Plain text content of the resume.
            jd_text: Plain text content of the job description.
            indent: JSON indentation level.

        Returns:
            JSON-formatted analysis result string.
        """
        result = self.analyze(resume_text, jd_text)
        return json.dumps(result, indent=indent, ensure_ascii=False)
