# AI Resume Analyzer Agent

An intelligent ATS (Applicant Tracking System) and career advisor that evaluates resumes against job descriptions using **Retrieval-Augmented Generation (RAG)** with semantic embeddings.

## Features

- **Resume Parsing** — Extracts Skills, Experience, Projects, and Education sections from text or PDF resumes
- **JD Parsing** — Extracts required skills, experience level, responsibilities, and technicality assessment
- **Semantic Matching (RAG)** — Uses sentence-transformer embeddings + cosine similarity for meaning-aware skill and content matching (not just keyword matching)
- **Skill Normalization** — Maps skill synonyms to canonical groups (e.g., "PyTorch" → "Deep Learning")
- **Weighted Scoring** — Computes a 0–100% match score: Skills (50%) + Experience (30%) + Projects (20%)
- **Actionable Suggestions** — Improvement tips, ATS optimization advice, and project ideas for weak resumes
- **Strict JSON Output** — Machine-readable structured output

## Installation

```bash
# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Download the spaCy English model (optional, for advanced NLP)
python -m spacy download en_core_web_sm
```

> **Note:** The sentence-transformer model (`all-MiniLM-L6-v2`) will be downloaded automatically on first run (~80 MB).

## Usage

### CLI — File mode

```bash
# Text resume + JD
python main.py --resume sample_data/sample_resume.txt --jd sample_data/sample_jd.txt

# PDF resume
python main.py --resume my_resume.pdf --jd job_description.txt

# Save output to a file
python main.py --resume resume.txt --jd jd.txt -o result.json
```

### CLI — Interactive mode

```bash
python main.py --interactive
```

Paste your resume text, type `END`, then paste the JD and type `END`.

### Python API

```python
from analyzer import ResumeAnalyzer

analyzer = ResumeAnalyzer()

resume_text = open("resume.txt").read()
jd_text = open("jd.txt").read()

result = analyzer.analyze(resume_text, jd_text)
print(result["match_score"])       # e.g., 62.5
print(result["missing_skills"])    # e.g., ["PyTorch", "Kubernetes"]

# Or get JSON directly
json_output = analyzer.analyze_to_json(resume_text, jd_text)
print(json_output)
```

## Output Format

```json
{
  "match_score": 62.5,
  "matched_skills": ["Python", "Docker", "AWS"],
  "missing_skills": ["PyTorch", "Kubernetes", "Spark"],
  "partial_matches": [
    "NLP (partially matched with: Scikit-learn, similarity: 58%)"
  ],
  "experience_analysis": "Found 2 experience entries. Experience shows moderate relevance...",
  "project_analysis": "Found 2 project(s). Projects show some relevance...",
  "improvement_suggestions": [
    "Add the following missing skills...",
    "Add measurable achievements..."
  ],
  "ats_optimization_tips": [
    "Use exact keywords from the job description...",
    "Use standard section headings..."
  ],
  "suggested_project_ideas": [
    "Build an end-to-end ML pipeline..."
  ]
}
```

## Architecture

```
main.py                  ← CLI entry point
analyzer.py              ← Main orchestrator
├── resume_parser.py     ← Resume text → structured sections
├── jd_parser.py         ← JD text → structured requirements
├── semantic_matcher.py  ← RAG-based semantic similarity engine
├── scorer.py            ← Weighted scoring system
├── suggestion_engine.py ← Actionable tip generator
├── skill_normalizer.py  ← Skill synonym mapping
└── config.py            ← Model, weights, thresholds, aliases
```

## Scoring Breakdown

| Component   | Weight | Description                                   |
|-------------|--------|-----------------------------------------------|
| Skills      | 50%    | Semantic match of resume skills vs JD skills   |
| Experience  | 30%    | Relevance of work history to responsibilities  |
| Projects    | 20%    | Alignment of projects with role requirements   |

For highly technical JDs (technicality > 0.6), an additional strictness penalty is applied if any component scores very low.

## Configuration

Edit [config.py](config.py) to customize:

- `EMBEDDING_MODEL` — Sentence-transformer model name
- `SKILL_WEIGHT` / `EXPERIENCE_WEIGHT` / `PROJECT_WEIGHT` — Scoring weights
- `EXACT_MATCH_THRESHOLD` / `PARTIAL_MATCH_THRESHOLD` — Similarity thresholds
- `SKILL_ALIASES` — Skill normalization mappings
