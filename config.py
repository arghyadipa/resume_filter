"""Configuration for the Resume Analyzer Agent."""

# Sentence-transformer model for semantic matching
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Scoring weights (must sum to 1.0)
SKILL_WEIGHT = 0.50
EXPERIENCE_WEIGHT = 0.30
PROJECT_WEIGHT = 0.20

# Semantic similarity thresholds
EXACT_MATCH_THRESHOLD = 0.85
PARTIAL_MATCH_THRESHOLD = 0.55

# Skill normalization mapping: variant -> canonical name
SKILL_ALIASES = {
    # Deep Learning / ML frameworks
    "pytorch": "Deep Learning",
    "tensorflow": "Deep Learning",
    "keras": "Deep Learning",
    "caffe": "Deep Learning",
    "mxnet": "Deep Learning",
    "jax": "Deep Learning",
    # ML general
    "scikit-learn": "Machine Learning",
    "sklearn": "Machine Learning",
    "xgboost": "Machine Learning",
    "lightgbm": "Machine Learning",
    "random forest": "Machine Learning",
    "svm": "Machine Learning",
    "logistic regression": "Machine Learning",
    # NLP
    "nltk": "NLP",
    "spacy": "NLP",
    "huggingface": "NLP",
    "transformers": "NLP",
    "bert": "NLP",
    "gpt": "NLP",
    "llm": "NLP",
    "large language model": "NLP",
    "text mining": "NLP",
    # Data Science
    "pandas": "Data Analysis",
    "numpy": "Data Analysis",
    "matplotlib": "Data Visualization",
    "seaborn": "Data Visualization",
    "plotly": "Data Visualization",
    "tableau": "Data Visualization",
    "power bi": "Data Visualization",
    # Cloud
    "aws": "Cloud Computing",
    "amazon web services": "Cloud Computing",
    "gcp": "Cloud Computing",
    "google cloud": "Cloud Computing",
    "azure": "Cloud Computing",
    "microsoft azure": "Cloud Computing",
    # Databases
    "mysql": "SQL Databases",
    "postgresql": "SQL Databases",
    "postgres": "SQL Databases",
    "sql server": "SQL Databases",
    "sqlite": "SQL Databases",
    "mongodb": "NoSQL Databases",
    "cassandra": "NoSQL Databases",
    "redis": "NoSQL Databases",
    "dynamodb": "NoSQL Databases",
    # Web
    "react": "Frontend Development",
    "reactjs": "Frontend Development",
    "angular": "Frontend Development",
    "vue": "Frontend Development",
    "vuejs": "Frontend Development",
    "django": "Backend Development",
    "flask": "Backend Development",
    "fastapi": "Backend Development",
    "express": "Backend Development",
    "node.js": "Backend Development",
    "nodejs": "Backend Development",
    "spring boot": "Backend Development",
    # DevOps
    "docker": "Containerization",
    "kubernetes": "Container Orchestration",
    "k8s": "Container Orchestration",
    "jenkins": "CI/CD",
    "github actions": "CI/CD",
    "gitlab ci": "CI/CD",
    "terraform": "Infrastructure as Code",
    "ansible": "Infrastructure as Code",
    # Languages
    "python": "Python",
    "java": "Java",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "c++": "C++",
    "c#": "C#",
    "golang": "Go",
    "go": "Go",
    "rust": "Rust",
    "r": "R",
    "scala": "Scala",
    "ruby": "Ruby",
    "swift": "Swift",
    "kotlin": "Kotlin",
}

# Section header patterns for resume parsing
RESUME_SECTION_PATTERNS = {
    "skills": [
        r"(?i)\b(?:technical\s+)?skills?\b",
        r"(?i)\bcore\s+competenc",
        r"(?i)\btechnolog",
        r"(?i)\btools?\s*(?:&|and)\s*technolog",
        r"(?i)\bproficienc",
    ],
    "experience": [
        r"(?i)\b(?:work|professional)\s+experience\b",
        r"(?i)\bexperience\b",
        r"(?i)\bemployment\s+history\b",
        r"(?i)\bwork\s+history\b",
    ],
    "projects": [
        r"(?i)\bprojects?\b",
        r"(?i)\bpersonal\s+projects?\b",
        r"(?i)\bacademic\s+projects?\b",
        r"(?i)^\s*(?:my\s+)?portfolio\s*$",
    ],
    "education": [
        r"(?i)\beducation\b",
        r"(?i)\bacademic\s+(?:background|qualif)",
        r"(?i)\bdegrees?\b",
        r"(?i)\bcertificat",
    ],
}
