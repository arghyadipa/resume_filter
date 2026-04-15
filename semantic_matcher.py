"""RAG-based semantic matching engine using sentence-transformers."""

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from config import EMBEDDING_MODEL, EXACT_MATCH_THRESHOLD, PARTIAL_MATCH_THRESHOLD
from skill_normalizer import normalize_skill


class SemanticMatcher:
    """Performs semantic similarity matching between resume and JD content."""

    def __init__(self):
        self._model = SentenceTransformer(EMBEDDING_MODEL)

    def _encode(self, texts: list[str]) -> np.ndarray:
        """Encode a list of texts into embedding vectors."""
        if not texts:
            return np.array([])
        return self._model.encode(texts, convert_to_numpy=True, show_progress_bar=False)

    def match_skills(
        self,
        resume_skills: list[str],
        jd_skills: list[str],
    ) -> dict:
        """Match resume skills against JD skills using semantic similarity.

        Returns dict with matched_skills, missing_skills, partial_matches,
        and skill_match_score.
        """
        if not jd_skills:
            return {
                "matched_skills": resume_skills[:],
                "missing_skills": [],
                "partial_matches": [],
                "skill_match_score": 100.0,
            }

        if not resume_skills:
            return {
                "matched_skills": [],
                "missing_skills": jd_skills[:],
                "partial_matches": [],
                "skill_match_score": 0.0,
            }

        # First pass: exact canonical matching
        resume_canonical = {normalize_skill(s).lower(): s for s in resume_skills}
        jd_canonical = {normalize_skill(s).lower(): s for s in jd_skills}

        matched = []
        remaining_jd = {}

        for jd_key, jd_orig in jd_canonical.items():
            if jd_key in resume_canonical:
                matched.append(jd_orig)
            else:
                remaining_jd[jd_key] = jd_orig

        if not remaining_jd:
            return {
                "matched_skills": matched,
                "missing_skills": [],
                "partial_matches": [],
                "skill_match_score": 100.0,
            }

        # Second pass: semantic matching for remaining skills
        remaining_jd_list = list(remaining_jd.values())
        resume_skill_list = list(resume_canonical.values())

        jd_embeddings = self._encode(remaining_jd_list)
        resume_embeddings = self._encode(resume_skill_list)

        if jd_embeddings.size == 0 or resume_embeddings.size == 0:
            return {
                "matched_skills": matched,
                "missing_skills": remaining_jd_list,
                "partial_matches": [],
                "skill_match_score": (len(matched) / len(jd_skills)) * 100,
            }

        sim_matrix = cosine_similarity(jd_embeddings, resume_embeddings)

        partial = []
        missing = []

        for i, jd_skill in enumerate(remaining_jd_list):
            max_sim = float(np.max(sim_matrix[i]))
            best_resume_idx = int(np.argmax(sim_matrix[i]))
            best_resume_skill = resume_skill_list[best_resume_idx]

            if max_sim >= EXACT_MATCH_THRESHOLD:
                matched.append(jd_skill)
            elif max_sim >= PARTIAL_MATCH_THRESHOLD:
                partial.append(
                    f"{jd_skill} (partially matched with: {best_resume_skill}, "
                    f"similarity: {max_sim:.0%})"
                )
            else:
                missing.append(jd_skill)

        total_jd = len(jd_skills)
        full_matches = len(matched)
        partial_matches = len(partial)
        score = ((full_matches + 0.5 * partial_matches) / total_jd) * 100

        return {
            "matched_skills": matched,
            "missing_skills": missing,
            "partial_matches": partial,
            "skill_match_score": round(min(score, 100.0), 1),
        }

    def compute_text_similarity(self, text_a: str, text_b: str) -> float:
        """Compute semantic similarity between two text blocks."""
        if not text_a.strip() or not text_b.strip():
            return 0.0

        embeddings = self._encode([text_a, text_b])
        sim = cosine_similarity(embeddings[:1], embeddings[1:])[0][0]
        return float(sim)

    def match_experience(
        self,
        resume_experience: list[dict],
        jd_responsibilities: list[str],
        jd_full_text: str,
    ) -> dict:
        """Evaluate how well resume experience matches JD requirements.

        Returns dict with score (0-100) and analysis text.
        """
        if not resume_experience:
            return {
                "score": 0.0,
                "analysis": "No work experience found in resume.",
            }

        # Build experience text from resume entries
        exp_texts = []
        for entry in resume_experience:
            parts = [entry.get("title_line", "")]
            parts.extend(entry.get("description", []))
            exp_texts.append(" ".join(parts))
        resume_exp_text = " ".join(exp_texts)

        # Compare against responsibilities
        if jd_responsibilities:
            resp_text = " ".join(jd_responsibilities)
            resp_sim = self.compute_text_similarity(resume_exp_text, resp_text)
        else:
            resp_sim = self.compute_text_similarity(resume_exp_text, jd_full_text)

        score = round(resp_sim * 100, 1)

        # Generate analysis
        num_entries = len(resume_experience)
        analysis_parts = [f"Found {num_entries} experience entr{'y' if num_entries == 1 else 'ies'}."]

        if score >= 70:
            analysis_parts.append(
                "Experience is highly relevant to the job requirements."
            )
        elif score >= 40:
            analysis_parts.append(
                "Experience shows moderate relevance. Some transferable skills detected."
            )
        else:
            analysis_parts.append(
                "Experience has limited direct relevance to this role. "
                "Consider highlighting transferable skills more prominently."
            )

        return {
            "score": score,
            "analysis": " ".join(analysis_parts),
        }

    def match_projects(
        self,
        resume_projects: list[dict],
        jd_full_text: str,
    ) -> dict:
        """Evaluate how well resume projects align with JD.

        Returns dict with score (0-100) and analysis text.
        """
        if not resume_projects:
            return {
                "score": 0.0,
                "analysis": "No projects found in resume. Adding relevant projects would strengthen the application.",
            }

        # Build project text
        proj_texts = []
        for proj in resume_projects:
            parts = [proj.get("title", "")]
            parts.extend(proj.get("description", []))
            proj_texts.append(" ".join(parts))

        # Individual project scores
        proj_scores = []
        for pt in proj_texts:
            sim = self.compute_text_similarity(pt, jd_full_text)
            proj_scores.append(sim)

        avg_score = round(float(np.mean(proj_scores)) * 100, 1) if proj_scores else 0.0

        analysis_parts = [f"Found {len(resume_projects)} project(s)."]

        if avg_score >= 60:
            analysis_parts.append(
                "Projects demonstrate strong alignment with the job requirements."
            )
        elif avg_score >= 30:
            analysis_parts.append(
                "Projects show some relevance. Consider emphasizing aspects "
                "that align more closely with the role."
            )
        else:
            analysis_parts.append(
                "Projects have limited relevance to the target role. "
                "Consider adding projects that better demonstrate required skills."
            )

        return {
            "score": avg_score,
            "analysis": " ".join(analysis_parts),
        }
