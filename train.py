import os
import joblib
from config import VECTORIZER_PATH, SKILLS_EXTRACTOR_PATH, RANKING_PIPELINE_PATH, WEIGHTS
from resume_parser import load_resume
from similarity import fit_tfidf
from skill_extractor import SkillExtractor
from utils import logger, check_and_download_resources

def train_model():
    """
    Fits the TF-IDF Vectorizer on sample resumes and saves the pipeline
    components (Vectorizer, SkillExtractor, and configurations) using Joblib.
    """
    # 1. Ensure NLTK and SpaCy resources are downloaded
    check_and_download_resources()
    
    # 2. Locate sample resumes for TF-IDF training corpus
    from config import SAMPLE_RESUMES_DIR
    corpus_texts = []
    
    if os.path.exists(SAMPLE_RESUMES_DIR):
        resume_files = [
            os.path.join(SAMPLE_RESUMES_DIR, f) 
            for f in os.listdir(SAMPLE_RESUMES_DIR) 
            if os.path.isfile(os.path.join(SAMPLE_RESUMES_DIR, f))
        ]
        logger.info(f"Found {len(resume_files)} sample resumes in {SAMPLE_RESUMES_DIR} to train TF-IDF.")
        
        for rf in resume_files:
            try:
                text = load_resume(rf)
                if text.strip():
                    corpus_texts.append(text)
            except Exception as e:
                logger.warning(f"Could not load resume {rf} during training: {e}")

    # Fallback corpus if no sample files exist yet
    if not corpus_texts:
        logger.info("No sample resumes found in training folder. Using baseline corporate profile corpus.")
        corpus_texts = [
            "Senior Python Developer. Technologies: Python, Django, Flask, FastAPI, Docker, Kubernetes, PostgreSQL, AWS, CI/CD, Git.",
            "Data Scientist. Expert in Machine Learning, Deep Learning, NLP, Computer Vision, Pandas, NumPy, Scikit-Learn, PyTorch, SQL.",
            "Product Manager. Strong communication, Agile, Scrum Master, CSPO, Jira, Trello, Product Strategy, Roadmap, leadership skills.",
            "DevOps Engineer. Expertise in AWS, Terraform, Ansible, Jenkins, CI/CD, Linux, Shell scripting, monitoring tools, Docker.",
            "Frontend Engineer. Specialized in HTML, CSS, React, Vue, TypeScript, Tailwind CSS, Javascript, Webpack, responsive web design.",
            "Database Administrator. Managing MySQL, Oracle, Postgres databases. Database tuning, SQL Server, query optimization."
        ]
        
    # 3. Fit TF-IDF Vectorizer on corpus
    vectorizer = fit_tfidf(corpus_texts)
    
    # 4. Initialize SkillExtractor
    extractor = SkillExtractor()
    
    # 5. Define parameters for Ranking Pipeline
    ranking_pipeline = {
        "weights": WEIGHTS,
        "education_levels": {
            "phd": 5,
            "master": 4,
            "bachelor": 3,
            "associate": 2,
            "high school": 1,
            "none": 0
        }
    }
    
    # Ensure models directory exists
    os.makedirs(os.path.dirname(VECTORIZER_PATH), exist_ok=True)
    
    # 6. Save model components
    joblib.dump(vectorizer, VECTORIZER_PATH)
    logger.info(f"Successfully saved TF-IDF Vectorizer to {VECTORIZER_PATH}")
    
    joblib.dump(extractor, SKILLS_EXTRACTOR_PATH)
    logger.info(f"Successfully saved Skill Extractor to {SKILLS_EXTRACTOR_PATH}")
    
    joblib.dump(ranking_pipeline, RANKING_PIPELINE_PATH)
    logger.info(f"Successfully saved Ranking Pipeline to {RANKING_PIPELINE_PATH}")
    
    logger.info("Pipeline training complete. Model components are saved and ready.")

if __name__ == "__main__":
    train_model()
