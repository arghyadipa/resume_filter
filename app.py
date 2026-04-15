"""Streamlit web interface for the Resume Analyzer Agent."""

import streamlit as st
import json
import tempfile
import os

from analyzer import ResumeAnalyzer
from resume_parser import extract_text_from_pdf


st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
)


@st.cache_resource
def load_analyzer():
    return ResumeAnalyzer()


def extract_resume_text(uploaded_file) -> str:
    """Extract text from uploaded file (PDF or plain text)."""
    name = uploaded_file.name.lower()

    if name.endswith(".pdf"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        try:
            return extract_text_from_pdf(tmp_path)
        finally:
            os.unlink(tmp_path)
    else:
        return uploaded_file.read().decode("utf-8")


def render_score_badge(score: float):
    """Render match score with color-coded badge."""
    if score >= 70:
        color = "#28a745"
        label = "Strong Match"
    elif score >= 40:
        color = "#ffc107"
        label = "Moderate Match"
    else:
        color = "#dc3545"
        label = "Weak Match"

    st.markdown(
        f"""
        <div style="text-align:center; padding:20px;">
            <div style="font-size:64px; font-weight:bold; color:{color};">{score}%</div>
            <div style="font-size:20px; color:{color}; font-weight:600;">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_skill_tags(skills: list[str], color: str):
    """Render skills as colored tags."""
    if not skills:
        st.caption("None")
        return
    tags = "".join(
        f'<span style="display:inline-block; background:{color}; color:#fff; '
        f'padding:4px 10px; margin:3px; border-radius:12px; font-size:14px;">'
        f"{s}</span>"
        for s in skills
    )
    st.markdown(tags, unsafe_allow_html=True)


# ── Header ──
st.title("📄 AI Resume Analyzer")
st.caption("Evaluate your resume against any job description using semantic matching")

st.divider()

# ── Input columns ──
col_resume, col_jd = st.columns(2)

with col_resume:
    st.subheader("Upload Resume")
    uploaded_file = st.file_uploader(
        "Drop your resume here (PDF or TXT)",
        type=["pdf", "txt"],
        help="Supports PDF and plain text files",
    )

    resume_text = ""
    if uploaded_file:
        with st.spinner("Extracting text from resume..."):
            resume_text = extract_resume_text(uploaded_file)
        st.success(f"Extracted {len(resume_text):,} characters")
        with st.expander("Preview extracted text", expanded=False):
            st.text(resume_text[:3000] + ("..." if len(resume_text) > 3000 else ""))

with col_jd:
    st.subheader("Paste Job Description")
    jd_text = st.text_area(
        "Paste the job description here",
        height=320,
        placeholder="Paste the full job description text here...",
    )

st.divider()

# ── Analyze button ──
can_analyze = bool(resume_text and jd_text.strip())

if st.button("🔍 Analyze Resume", type="primary", disabled=not can_analyze, use_container_width=True):
    with st.spinner("Loading model & analyzing..."):
        analyzer = load_analyzer()
        result = analyzer.analyze(resume_text, jd_text)

    st.divider()

    # ── Score ──
    render_score_badge(result["match_score"])

    st.divider()

    # ── Skills breakdown ──
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("#### ✅ Matched Skills")
        render_skill_tags(result["matched_skills"], "#28a745")

    with c2:
        st.markdown("#### ⚠️ Partial Matches")
        render_skill_tags(result["partial_matches"], "#ffc107")

    with c3:
        st.markdown("#### ❌ Missing Skills")
        render_skill_tags(result["missing_skills"], "#dc3545")

    st.divider()

    # ── Experience & Projects ──
    exp_col, proj_col = st.columns(2)

    with exp_col:
        st.markdown("#### 💼 Experience Analysis")
        st.info(result["experience_analysis"])

    with proj_col:
        st.markdown("#### 🛠️ Project Analysis")
        st.info(result["project_analysis"])

    st.divider()

    # ── Suggestions ──
    sug_col, ats_col = st.columns(2)

    with sug_col:
        st.markdown("#### 💡 Improvement Suggestions")
        for tip in result.get("improvement_suggestions", []):
            st.markdown(f"- {tip}")

    with ats_col:
        st.markdown("#### 🎯 ATS Optimization Tips")
        for tip in result.get("ats_optimization_tips", []):
            st.markdown(f"- {tip}")

    # ── Project ideas (weak resumes) ──
    if result.get("suggested_project_ideas"):
        st.divider()
        st.markdown("#### 🚀 Suggested Project Ideas")
        for i, idea in enumerate(result["suggested_project_ideas"], 1):
            st.markdown(f"**{i}.** {idea}")

    # ── Raw JSON ──
    st.divider()
    with st.expander("View raw JSON output"):
        st.json(result)

elif not can_analyze:
    if not resume_text and not jd_text.strip():
        st.info("Upload a resume and paste a job description to get started.")
    elif not resume_text:
        st.warning("Please upload your resume.")
    else:
        st.warning("Please paste the job description.")
