# AI-Powered Resume Screening & Candidate Ranking System

An enterprise-grade, offline-first Artificial Intelligence model and Natural Language Processing (NLP) pipeline designed to automatically screen, parse, analyze, and rank job candidate resumes against a target Job Description (JD). 

The system operates fully locally, making it secure and suitable for processing confidential applicant profiles.

---

## Objectives
* **Automate CV Screening**: Eliminate manual resume reviews by automatically extracting candidate experience, education, skills, and certifications.
* **Objective Semantic Evaluation**: Compare resume text with a target Job Description using Machine Learning vector representations (TF-IDF) and Cosine Similarity.
* **Weighted Ranking**: Rank candidates using an industry-standard ATS scoring framework combining multiple criteria.
* **Actionable Summarization**: Generate template-based AI summaries, strengths, and weaknesses for recruiter review.

---

## System Pipeline Architecture

```mermaid
graph TD
    A[Resumes: PDF, DOCX, TXT] --> B[resume_parser]
    C[Job Description: Text/File] --> D[job_description_parser]
    B --> E[preprocessing]
    D --> E
    E --> F[NLP Pipeline: Lowercase, Stopwords, Lemmatize]
    F --> G[skill_extractor]
    F --> H[feature_engineering]
    G --> I[similarity: TF-IDF + Cosine Sim]
    H --> J[ranking: Weighted Scoring & AI summaries]
    I --> J
    J --> K[Ranked Pandas DataFrame]
```

1. **Resume Parsing**: Unified readers load text from PDF, DOCX, and TXT files, handling corruptions gracefully.
2. **NLP Preprocessing**: Normalizes text through lowercasing, punctuation/digit removal, tokenization, lemmatization (SpaCy/NLTK), and stopword filtering.
3. **Information Extraction**: Matches and extracts emails, phone numbers, and skills across 8 core categories (Programming Languages, Frameworks, Libraries, Databases, Tools, Cloud, Technical Skills, Soft Skills).
4. **JD Analysis**: Extracts required experience (years) and education levels from the job description automatically.
5. **Feature Engineering**: Calculates specific indices (Skill Match, Experience Match, Education Match, Certification Match, Project Score, Keyword Density).
6. **Similarity Modeling**: Measures semantic similarity using TF-IDF vectors and Cosine Similarity (0-100 scale).
7. **Weighted Ranking**: Computes the final ATS Score (40% Similarity, 30% Skill, 15% Experience, 10% Education, 5% Certification) and sorts profiles.

---

## Folder Structure
```
AI_Resume_Screening_Model/
│
├── config.py                  # Vocabulary lists, degree maps, weights and file configurations
├── utils.py                   # System loggers, downloader helpers for NLTK/SpaCy models
├── preprocessing.py           # Text cleaning, stopword removal, and word lemmatization
├── resume_parser.py           # File readers for PDF, DOCX, TXT with fallback strategies
├── job_description_parser.py  # Job description parser and requirement extraction heuristics
├── skill_extractor.py         # Regular-expression based skill and certification classifier
├── feature_engineering.py     # Experience, education, project, and keyword scoring algorithms
├── similarity.py              # TF-IDF fitting and Cosine Similarity computations
├── ranking.py                 # Weighted ATS scoring, rank indexing, and candidate summary generation
├── train.py                   # Model trainer that fits the TF-IDF vectorizer and dumps pipeline objects
├── predict.py                 # Primary prediction execution script and CLI runner
├── generate_sample_data.py    # Mock data generator (creates resumes & job descriptions)
│
├── models/                    # Serialized pipeline binaries (.joblib)
├── sample_data/               # Subdirectory populated with test files
│   ├── resumes/               # 10 test resumes (PDF, DOCX, TXT formats)
│   └── job_descriptions/      # 2 test job description files
│
├── requirements.txt           # Python dependencies
└── README.md                  # System documentation
```

---

## Installation

### Prerequisites
* Python 3.9, 3.10, 3.11, or 3.12 installed on your system.

### Steps
1. Navigate to the project directory:
   ```powershell
   cd C:\Users\NIKHIL KUMAR\.gemini\antigravity\scratch\AI_Resume_Screening_Model
   ```
2. Create and activate a Python virtual environment:
   ```powershell
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   # Windows Command Prompt
   .\.venv\Scripts\activate.bat
   ```
3. Install package dependencies:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

---

## Model API & Usage

The package exposes modular functions and a single orchestration API:

```python
from predict import predict

# Run screening
results_df = predict(
    job_description="sample_data/job_descriptions/software_engineer_jd.txt",
    resume_files=[
        "sample_data/resumes/john_doe_resume.pdf",
        "sample_data/resumes/jane_smith_resume.pdf",
        "sample_data/resumes/emily_davis_resume.txt"
    ]
)

# results_df is a pandas DataFrame sorted by overall ATS score
print(results_df[["rank", "candidate_name", "overall_score"]])
```

### Key Reusable Pipeline Functions
* `load_resume(file_path)`: Extract text from file paths.
* `extract_resume_information(file_path)`: Return dict of candidate name, email, phone, and text.
* `extract_job_description(source)`: Return dict of JD requirements (education, experience, text).
* `preprocess_text(text)`: Run lemmatization and cleaning pipeline.
* `extract_skills(text)`: Perform skill category matching.
* `compute_similarity(vectorizer, jd_text, resume_text)`: Return TF-IDF cosine similarity.
* `calculate_scores(candidate_info, jd_info, vectorizer, extractor)`: Calculate sub-scores, overall score, and AI feedback.
* `rank_candidates(candidate_list)`: Sort candidates and return ranked DataFrame.

---

## Running the Application

### 1. Pre-populate Sample Data
First, run the data generator script to populate mock candidate profiles (Software Engineer, Data Scientist, Product Manager, DevOps, Frontend, Marketing, Database Administrator, and a corrupted PDF file simulation):
```powershell
python generate_sample_data.py
```

### 2. Fit the Model (Training Phase)
Run the training script to prepare the NLP resource downloads and fit the TF-IDF Vectorizer on the candidate resume corpus:
```powershell
python train.py
```

### 3. Screen and Rank Candidates (Inference CLI)
Run predictions against a job description. The script automatically prints candidate scores in a ranked table and writes a CSV report to `ranking_report.csv`:
```powershell
python predict.py
```

To run predictions with custom files:
```powershell
python predict.py --jd "sample_data/job_descriptions/software_engineer_jd.txt" --resumes "sample_data/resumes/john_doe_resume.pdf" "sample_data/resumes/jane_smith_resume.pdf" --output "my_rankings.csv"
```

---

## Future Improvements
* **Synonym Expansion**: Integrate WordNet/Word2Vec synonym matching for skills (e.g. matching "ML" with "Machine Learning").
* **Semantic Name Entity Recognition**: Train custom NER models on resume headers to improve parsing of contact fields.
* **Interactive Dashboard Integration**: Build a lightweight web-interface wrapper (e.g. Streamlit) for user uploads.
* **Deep Match Explainer**: Generate heatmaps highlighting exact matching paragraphs within the resume.
