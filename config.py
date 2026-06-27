import os

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
SAMPLE_DATA_DIR = os.path.join(BASE_DIR, "sample_data")
SAMPLE_RESUMES_DIR = os.path.join(SAMPLE_DATA_DIR, "resumes")
SAMPLE_JDS_DIR = os.path.join(SAMPLE_DATA_DIR, "job_descriptions")

# Create directories if they do not exist
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(SAMPLE_RESUMES_DIR, exist_ok=True)
os.makedirs(SAMPLE_JDS_DIR, exist_ok=True)

# Model paths
VECTORIZER_PATH = os.path.join(MODELS_DIR, "tfidf_vectorizer.joblib")
SKILLS_EXTRACTOR_PATH = os.path.join(MODELS_DIR, "skills_extractor.joblib")
RANKING_PIPELINE_PATH = os.path.join(MODELS_DIR, "ranking_pipeline.joblib")

# Weights for overall ATS score calculation
WEIGHTS = {
    "similarity": 0.40,
    "skill_match": 0.30,
    "experience": 0.15,
    "education": 0.10,
    "certification": 0.05
}

# Standard education hierarchy and scores
EDUCATION_LEVELS = {
    "none": 0,
    "high school": 1,
    "associate": 2,
    "bachelor": 3,
    "master": 4,
    "phd": 5
}

# Map common degree strings to standard levels
DEGREE_MAP = {
    "ph.d": "phd",
    "phd": "phd",
    "doctorate": "phd",
    "doctor": "phd",
    "master": "master",
    "ms": "master",
    "m.s": "master",
    "msc": "master",
    "m.sc": "master",
    "mba": "master",
    "m.b.a": "master",
    "mtech": "master",
    "m.tech": "master",
    "bachelor": "bachelor",
    "bs": "bachelor",
    "b.s": "bachelor",
    "ba": "bachelor",
    "b.a": "bachelor",
    "btech": "bachelor",
    "b.tech": "bachelor",
    "bsc": "bachelor",
    "b.sc": "bachelor",
    "associate": "associate",
    "high school": "high school",
    "diploma": "high school"
}

# Predefined skills categorized as requested
SKILL_CATEGORIES = {
    "programming_languages": [
        "python", "javascript", "java", "c++", "c#", "go", "golang", "ruby", "php", 
        "swift", "kotlin", "rust", "typescript", "scala", "r", "sql", "html", "css", 
        "bash", "shell", "perl", "dart", "objective-c", "matlab"
    ],
    "frameworks": [
        "django", "flask", "fastapi", "spring", "spring boot", "react", "angular", 
        "vue", "next.js", "nextjs", "express", "laravel", "rails", "asp.net", 
        "bootstrap", "tailwind", "flutter", "react native", "svelte"
    ],
    "libraries": [
        "numpy", "pandas", "scikit-learn", "sklearn", "tensorflow", "pytorch", "keras", 
        "nltk", "spacy", "opencv", "matplotlib", "seaborn", "scipy", "beautifulsoup", 
        "selenium", "requests", "jquery", "redux", "graphql", "transformers"
    ],
    "databases": [
        "mysql", "postgresql", "postgres", "mongodb", "sqlite", "redis", "oracle", 
        "microsoft sql server", "mssql", "cassandra", "dynamodb", "neo4j", "mariadb", 
        "elasticsearch", "firebase"
    ],
    "tools": [
        "git", "github", "gitlab", "docker", "kubernetes", "jenkins", "ansible", 
        "terraform", "maven", "gradle", "npm", "pip", "postman", "jira", "confluence", 
        "slack", "trello", "webpack", "vite", "visual studio code", "vscode"
    ],
    "cloud_technologies": [
        "aws", "amazon web services", "azure", "gcp", "google cloud", "google cloud platform", 
        "heroku", "digitalocean", "cloudflare", "firebase"
    ],
    "technical_skills": [
        "machine learning", "deep learning", "nlp", "natural language processing", 
        "computer vision", "data analysis", "data science", "software engineering", 
        "web development", "mobile development", "devops", "ci/cd", "agile", "scrum", 
        "object-oriented programming", "oop", "rest api", "apis", "microservices", 
        "system design", "database design", "data structures", "algorithms", 
        "cybersecurity", "network security", "cloud computing", "big data", "hadoop", "spark"
    ],
    "soft_skills": [
        "communication", "teamwork", "collaboration", "leadership", "problem solving", 
        "critical thinking", "time management", "adaptability", "creativity", 
        "work ethic", "interpersonal skills", "project management", "negotiation", 
        "conflict resolution", "presentation", "public speaking", "mentoring"
    ]
}

# Certifications search list
COMMON_CERTIFICATIONS = [
    "pmp", "project management professional", 
    "aws certified", "aws solutions architect", "aws developer",
    "certified scrum master", "csm",
    "certified scrum product owner", "cspo",
    "ccna", "ccnp", "cisco certified",
    "cissp", "certified information systems security professional",
    "comptia", "comptia a+", "comptia network+", "comptia security+",
    "google cloud certified", "azure certified", "microsoft certified",
    "itil", "six sigma", "prince2", "salesforce certified"
]
