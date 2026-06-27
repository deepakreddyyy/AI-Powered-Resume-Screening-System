import pandas as pd
from config import WEIGHTS, EDUCATION_LEVELS
from utils import logger

def generate_ai_feedback(cand_name, scores, matched_skills, missing_skills, candidate_exp, jd_exp, candidate_ed, jd_ed, certs):
    """
    Generates Strengths, Weaknesses, and an AI Summary for a candidate based on profile match.
    """
    strengths = []
    weaknesses = []
    
    # 1. Experience Check
    if candidate_exp >= jd_exp:
        if jd_exp > 0:
            strengths.append(f"Exceeds/meets required experience of {jd_exp} years (has {candidate_exp:.1f} years).")
        else:
            strengths.append(f"Has {candidate_exp:.1f} years of relevant experience.")
    else:
        weaknesses.append(f"Experience gap: has {candidate_exp:.1f} years, but job requires {jd_exp} years.")
        
    # 2. Education Check
    cand_ed_val = EDUCATION_LEVELS.get(candidate_ed, 0)
    jd_ed_val = EDUCATION_LEVELS.get(jd_ed, 0)
    if cand_ed_val >= jd_ed_val:
        if jd_ed_val > 0:
            strengths.append(f"Meets education requirement of '{jd_ed.upper()}' (has '{candidate_ed.upper()}').")
        else:
            strengths.append(f"Highest degree is '{candidate_ed.upper()}'.")
    else:
        weaknesses.append(f"Education gap: holds '{candidate_ed.upper()}', but job requires '{jd_ed.upper()}'.")
        
    # 3. Skill Matches
    if matched_skills:
        top_matches = sorted(list(matched_skills))[:5]
        strengths.append(f"Matches key job skills: {', '.join(top_matches)}.")
    else:
        weaknesses.append("No direct skill matches found for job description requirements.")
        
    # 4. Missing Skills
    if missing_skills:
        top_missing = sorted(list(missing_skills))[:5]
        weaknesses.append(f"Missing required/preferred skills: {', '.join(top_missing)}.")
    else:
        strengths.append("Possesses all primary skills mentioned in the job description.")
        
    # 5. Certifications
    if certs:
        strengths.append(f"Holds relevant certifications: {', '.join(certs)}.")
    elif jd_ed_val > 0 and len(certs) == 0:
        weaknesses.append("No professional certifications detected in profile.")
        
    # 6. Overall Fit & Summary
    overall_score = scores["overall"]
    if overall_score >= 80.0:
        fit_tier = "Excellent"
        action_phrase = "strongly recommended for an interview"
    elif overall_score >= 65.0:
        fit_tier = "Strong"
        action_phrase = "recommended for further technical screening"
    elif overall_score >= 50.0:
        fit_tier = "Moderate"
        action_phrase = "suitable for consideration if top profiles are unavailable"
    else:
        fit_tier = "Weak"
        action_phrase = "unlikely to match core job expectations"

    summary = (
        f"{cand_name} is a {fit_tier} fit for the role, achieving an Overall ATS Score of {overall_score:.1f}/100. "
        f"They offer {candidate_exp:.1f} years of experience and a highest education level of '{candidate_ed.title()}'. "
        f"Their primary strengths are in: {', '.join(list(matched_skills)[:3]) if matched_skills else 'core domains'}. "
        f"They are {action_phrase}."
    )
    
    # Handle empty listings
    if not strengths:
        strengths.append("General alignment with job posting.")
    if not weaknesses:
        weaknesses.append("No critical gaps identified in skills or experience.")
        
    return strengths, weaknesses, summary

def calculate_overall_score(similarity, skill_match, experience, education, certification):
    """
    Computes the weighted Overall ATS Score using weights defined in config.
    """
    overall = (
        similarity * WEIGHTS["similarity"] +
        skill_match * WEIGHTS["skill_match"] +
        experience * WEIGHTS["experience"] +
        education * WEIGHTS["education"] +
        certification * WEIGHTS["certification"]
    )
    return min(max(overall, 0.0), 100.0)

def rank_candidates(candidate_list):
    """
    Aggregates candidates, computes final rank, and converts to a sorted Pandas DataFrame.
    """
    if not candidate_list:
        logger.warning("No candidate records provided to rank_candidates.")
        return pd.DataFrame()
        
    # Create DataFrame
    df = pd.DataFrame(candidate_list)
    
    # Sort by overall score descending
    df = df.sort_values(by="overall_score", ascending=False).reset_index(drop=True)
    
    # Assign Rank
    df["rank"] = df.index + 1
    
    # Rearrange columns for optimal display as requested
    cols = [
        "rank", "candidate_name", "resume_file_name", "overall_score", 
        "similarity_score", "skill_match_percentage", "experience_score", 
        "education_score", "certification_score", "missing_skills", 
        "strengths", "weaknesses", "ai_generated_summary"
    ]
    
    # Filter to make sure we only output requested columns
    existing_cols = [c for c in cols if c in df.columns]
    df = df[existing_cols]
    
    logger.info(f"Successfully ranked {len(df)} candidates.")
    return df
