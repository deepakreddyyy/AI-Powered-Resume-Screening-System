import os
import argparse
import joblib
import pandas as pd

# Import other modular pipeline components
from config import VECTORIZER_PATH, SKILLS_EXTRACTOR_PATH, RANKING_PIPELINE_PATH
from resume_parser import load_resume as parser_load_resume, extract_resume_information as parser_extract_resume_info
from job_description_parser import extract_job_description as parser_extract_jd
from preprocessing import preprocess_text as pipeline_preprocess_text
from similarity import compute_similarity as pipeline_compute_similarity
from feature_engineering import (
    extract_highest_education, calculate_education_score,
    extract_experience_years, calculate_experience_score,
    extract_projects_count, calculate_project_score,
    calculate_keyword_density, calculate_skill_match_score,
    calculate_certification_score
)
from ranking import calculate_overall_score, generate_ai_feedback, rank_candidates as pipeline_rank_candidates
from train import train_model
from utils import logger

# Reusable API Wrappers as required by the user specification
def load_resume(file_path):
    """API function to load raw text from a resume file."""
    return parser_load_resume(file_path)

def extract_resume_information(file_path):
    """API function to extract structured information (name, email, phone, raw text) from a resume."""
    return parser_extract_resume_info(file_path)

def extract_job_description(source):
    """API function to load and parse job description requirements."""
    return parser_extract_jd(source)

def preprocess_text(text):
    """API function to preprocess text using tokenization, stopword removal, and lemmatization."""
    return pipeline_preprocess_text(text)

def extract_skills(text, extractor=None):
    """
    API function to extract skills and certifications from text.
    If extractor is not provided, loads it from model files.
    """
    if extractor is None:
        extractor = load_skills_extractor()
    return extractor.extract_skills(text)

def compute_similarity(vectorizer, jd_text, resume_text):
    """API function to calculate cosine similarity using a TF-IDF Vectorizer."""
    return pipeline_compute_similarity(vectorizer, jd_text, resume_text)

def calculate_scores(candidate_info, jd_info, vectorizer, extractor):
    """
    API function to compute all feature scores, overall ATS score, 
    and AI-generated summary/feedback.
    """
    # 1. Extract candidate features from resume text
    cand_text = candidate_info["text"]
    cand_name = candidate_info["name"]
    
    cand_ed = extract_highest_education(cand_text)
    cand_exp = extract_experience_years(cand_text)
    cand_projects = extract_projects_count(cand_text)
    
    # Extract candidate skills & certifications
    cand_skills_cat, cand_skills_set = extractor.extract_skills(cand_text)
    cand_certs = extractor.extract_certifications(cand_text)
    
    # 2. Extract job requirements
    jd_text = jd_info["text"]
    jd_exp = jd_info["required_experience"]
    jd_ed = jd_info["required_education"]
    
    # Extract JD required skills
    _, jd_skills_set = extractor.extract_skills(jd_text)
    
    # 3. Calculate match metrics
    sim_score = compute_similarity(vectorizer, jd_text, cand_text)
    skill_match = calculate_skill_match_score(cand_skills_set, jd_skills_set)
    exp_score = calculate_experience_score(cand_exp, jd_exp)
    ed_score = calculate_education_score(cand_ed, jd_ed)
    cert_score = calculate_certification_score(cand_certs, jd_text)
    
    # Additional features for feedback (optional projects/keywords)
    proj_score = calculate_project_score(cand_projects)
    kw_density = calculate_keyword_density(cand_text, jd_text)
    
    # 4. Calculate Overall ATS Score (weighted average)
    overall_score = calculate_overall_score(sim_score, skill_match, exp_score, ed_score, cert_score)
    
    # 5. Extract missing skills
    missing_skills = jd_skills_set.difference(cand_skills_set)
    matched_skills = jd_skills_set.intersection(cand_skills_set)
    
    # 6. Generate AI Feedback and Heuristic Summary
    scores_dict = {"overall": overall_score}
    strengths, weaknesses, summary = generate_ai_feedback(
        cand_name, scores_dict, matched_skills, missing_skills,
        cand_exp, jd_exp, cand_ed, jd_ed, cand_certs
    )
    
    return {
        "candidate_name": cand_name,
        "similarity_score": round(sim_score, 2),
        "skill_match_percentage": round(skill_match, 2),
        "experience_score": round(exp_score, 2),
        "education_score": round(ed_score, 2),
        "certification_score": round(cert_score, 2),
        "overall_score": round(overall_score, 2),
        "missing_skills": list(missing_skills),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "ai_generated_summary": summary
    }

def rank_candidates(candidate_list):
    """API function to rank candidates based on overall scores."""
    return pipeline_rank_candidates(candidate_list)

# Lazy-loading helpers for serialized models
def load_tfidf_vectorizer():
    if not os.path.exists(VECTORIZER_PATH):
        logger.info("TF-IDF Vectorizer not found. Triggering automated model training...")
        train_model()
    return joblib.load(VECTORIZER_PATH)

def load_skills_extractor():
    if not os.path.exists(SKILLS_EXTRACTOR_PATH):
        logger.info("Skill Extractor not found. Triggering automated model training...")
        train_model()
    return joblib.load(SKILLS_EXTRACTOR_PATH)

# Main prediction orchestration entrypoint
def predict(job_description, resume_files):
    """
    Main prediction pipeline. Matches multiple resumes against a job description.
    
    Parameters:
        - job_description: str (either path to JD file OR raw JD text)
        - resume_files: list of str (paths to resume files)
        
    Returns:
        - Ranked candidates Pandas DataFrame.
    """
    if not resume_files:
        logger.error("No resumes provided for screening.")
        return pd.DataFrame()
        
    # 1. Load vectorizer and skill extractor models
    try:
        vectorizer = load_tfidf_vectorizer()
        extractor = load_skills_extractor()
    except Exception as e:
        logger.error(f"Error loading models: {e}. Attempting recovery by retraining...")
        train_model()
        vectorizer = load_tfidf_vectorizer()
        extractor = load_skills_extractor()
        
    # 2. Parse Job Description
    jd_info = extract_job_description(job_description)
    if not jd_info["text"].strip():
        logger.error("Job Description is empty or parsing failed. Cannot run prediction.")
        return pd.DataFrame()
        
    logger.info(f"Loaded Job Description. Required Experience: {jd_info['required_experience']} years, Required Education: {jd_info['required_education']}")
    
    # 3. Process Resumes
    processed_candidates = []
    
    for idx, rf in enumerate(resume_files):
        logger.info(f"Processing candidate resume ({idx+1}/{len(resume_files)}): {rf}")
        try:
            # Check file exists
            if not os.path.exists(rf):
                logger.warning(f"File not found: {rf}. Skipping candidate.")
                continue
                
            candidate_info = extract_resume_information(rf)
            
            # Check for empty resume content
            if not candidate_info["text"].strip():
                logger.warning(f"Resume {rf} is empty or parsing returned no text. Assigning baseline/zero metrics.")
                # Base candidate structure for failures
                candidate_info["text"] = "empty"
                
            scores = calculate_scores(candidate_info, jd_info, vectorizer, extractor)
            scores["resume_file_name"] = os.path.basename(rf)
            processed_candidates.append(scores)
            
        except Exception as e:
            logger.error(f"Failed to process candidate resume {rf}: {e}. Handling gracefully.")
            # Graceful error record
            err_record = {
                "candidate_name": os.path.splitext(os.path.basename(rf))[0].title(),
                "resume_file_name": os.path.basename(rf),
                "similarity_score": 0.0,
                "skill_match_percentage": 0.0,
                "experience_score": 0.0,
                "education_score": 0.0,
                "certification_score": 0.0,
                "overall_score": 0.0,
                "missing_skills": [],
                "strengths": ["None (File parsing failure)"],
                "weaknesses": ["System failed to extract information from this file (corrupt or unsupported)."],
                "ai_generated_summary": f"Could not process candidate resume {os.path.basename(rf)} due to system extraction errors."
            }
            processed_candidates.append(err_record)

    # 4. Rank candidates and return DataFrame
    ranked_df = rank_candidates(processed_candidates)
    return ranked_df

# CLI Script Entrypoint
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI-Powered Resume Screening & Candidate Ranking System")
    parser.add_argument("--jd", type=str, help="Path to Job Description file or direct JD text string")
    parser.add_argument("--resumes", type=str, nargs="+", help="Space-separated paths to candidate resume files")
    parser.add_argument("--output", type=str, default="ranking_report.csv", help="Path to save ranked results CSV (default: ranking_report.csv)")
    
    args = parser.parse_args()
    
    # Interactive CLI demo / sample runner if no arguments are passed
    if not args.jd or not args.resumes:
        logger.info("No parameters provided. Running with sample data...")
        # Check if sample folders exist, if not, generate them (handled in verify stage)
        # We will use some mock inputs if folders are empty
        from config import SAMPLE_JDS_DIR, SAMPLE_RESUMES_DIR
        
        sample_jd_path = os.path.join(SAMPLE_JDS_DIR, "software_engineer_jd.txt")
        if not os.path.exists(sample_jd_path):
            logger.warning("Sample Job Description file not found. Please run the sample generation script first.")
            # Set direct text sample
            jd_input = "Looking for a Senior Python Software Engineer. Must have 5 years experience, a Master's degree, and skills in Django, Postgres, AWS, and Git."
        else:
            jd_input = sample_jd_path
            
        if os.path.exists(SAMPLE_RESUMES_DIR):
            res_files = [
                os.path.join(SAMPLE_RESUMES_DIR, f) 
                for f in os.listdir(SAMPLE_RESUMES_DIR) 
                if os.path.isfile(os.path.join(SAMPLE_RESUMES_DIR, f))
            ]
        else:
            res_files = []
            
        if not res_files:
            logger.warning("No sample resumes found to screen. Running is skipped.")
        else:
            logger.info(f"Screening {len(res_files)} sample resumes against JD...")
            results = predict(jd_input, res_files)
            print("\n" + "="*50 + " ATS CANDIDATE RANKINGS " + "="*50)
            print(results.to_string(index=False, columns=["rank", "candidate_name", "overall_score", "similarity_score", "skill_match_percentage"]))
            print("="*124 + "\n")
            
            # Save CSV
            results.to_csv(args.output, index=False)
            logger.info(f"Full ranking report saved to {args.output}")
    else:
        # User CLI execution
        results = predict(args.jd, args.resumes)
        if not results.empty:
            print("\n" + "="*50 + " ATS CANDIDATE RANKINGS " + "="*50)
            print(results.to_string(index=False, columns=["rank", "candidate_name", "overall_score", "similarity_score", "skill_match_percentage"]))
            print("="*124 + "\n")
            results.to_csv(args.output, index=False)
            logger.info(f"Full ranking report saved to {args.output}")
        else:
            logger.error("No results generated.")
