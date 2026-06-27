import re
from datetime import datetime
from config import DEGREE_MAP, EDUCATION_LEVELS, COMMON_CERTIFICATIONS
from preprocessing import preprocess_text
from utils import logger

def extract_highest_education(text):
    """
    Parses education degree levels from text.
    Returns the highest standard education level found (e.g. bachelor, master, phd).
    """
    if not text:
        return "none"
        
    text_lower = text.lower()
    highest_level = "none"
    highest_score = 0
    
    for degree_term, level in DEGREE_MAP.items():
        pattern = r'\b' + re.escape(degree_term) + r'\b'
        if re.search(pattern, text_lower):
            score = EDUCATION_LEVELS.get(level, 0)
            if score > highest_score:
                highest_score = score
                highest_level = level
                
    return highest_level

def calculate_education_score(candidate_level, required_level):
    """
    Compares candidate education level with required level.
    Returns a score normalized to 0-100.
    """
    cand_val = EDUCATION_LEVELS.get(candidate_level, 0)
    req_val = EDUCATION_LEVELS.get(required_level, 0)
    
    if req_val == 0:
        return 100.0 # No requirement specified
        
    if cand_val >= req_val:
        return 100.0
        
    # Return fractional score
    return (cand_val / req_val) * 100.0

def extract_experience_years(text):
    """
    Extracts candidate years of experience from resume text.
    Utilizes regex direct mentions and date ranges.
    """
    if not text:
        return 0.0
        
    text_lower = text.lower()
    years = []
    
    # 1. Regex search for direct mentions: "X+ years", "X yrs experience", etc.
    direct_patterns = [
        r'(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)(?:\s+of)?\s*(?:relevant|work|professional)?\s*experience',
        r'(?:total\s+of\s+)?(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+in\b',
        r'experience:\s*(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)'
    ]
    
    for pattern in direct_patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            try:
                val = float(m)
                if val < 30.0: # Filter outliers
                    years.append(val)
            except ValueError:
                continue

    # 2. Parse date ranges (e.g. 2018 - 2022, Jan 2019 - Present)
    # Match standard formats: 4-digit years separated by dash/to
    # Group 1: start year, Group 2: end year or present
    date_pattern = r'\b(19\d{2}|20\d{2})\s*[-–—to]+\s*(19\d{2}|20\d{2}|present|current|now)\b'
    date_matches = re.findall(date_pattern, text_lower)
    
    current_year = 2026 # Local time metadata anchor is 2026
    date_derived_years = 0.0
    
    for start, end in date_matches:
        try:
            start_yr = int(start)
            if end in ['present', 'current', 'now']:
                end_yr = current_year
            else:
                end_yr = int(end)
                
            diff = end_yr - start_yr
            if 0 < diff <= 15: # Standard job duration bounds
                date_derived_years += diff
        except ValueError:
            continue
            
    # Combine results: take the maximum of directly mentioned years or summed date ranges
    direct_max = max(years) if years else 0.0
    
    # Ensure years of experience is capped at a reasonable limit (e.g., 30 years)
    final_years = max(direct_max, date_derived_years)
    return min(final_years, 30.0)

def calculate_experience_score(candidate_years, required_years):
    """
    Compares candidate experience with required experience.
    Returns a score normalized to 0-100.
    """
    if required_years == 0:
        return 100.0
        
    if candidate_years >= required_years:
        return 100.0
        
    if candidate_years <= 0:
        return 0.0
        
    return (candidate_years / required_years) * 100.0

def extract_projects_count(text):
    """
    Finds count of projects mentioned in the resume.
    Looks for project sections and bullet markers.
    """
    if not text:
        return 0
        
    text_lower = text.lower()
    
    # Find project headers
    project_headers = [r'projects', r'academic projects', r'personal projects', r'key projects']
    has_project_section = False
    
    for header in project_headers:
        pattern = r'\b' + header + r'\b'
        if re.search(pattern, text_lower):
            has_project_section = True
            break
            
    # Simple heuristics: count words like "Project 1", "Project Title", "Project - ", "Key Project"
    # or count occurrences of "project" (excluding "project manager" or similar job titles)
    text_cleaned = re.sub(r'\bproject\s+(?:manager|management|lead|director)\b', '', text_lower)
    project_word_count = len(re.findall(r'\bproject\b', text_cleaned))
    
    # Count bullet points starting with words indicating a project description
    # If there is a projects section, count bullets under it
    bullets_count = len(re.findall(r'^\s*[-•*]\s+', text, re.MULTILINE))
    
    if has_project_section:
        # If there's a projects section, we assume a solid project count (at least 3 if many bullets, or matches word count)
        count = max(3, min(project_word_count, 6))
    else:
        count = min(project_word_count, 5)
        
    return count

def calculate_project_score(project_count):
    """
    Scores based on project count.
    - 0 projects: 0
    - 1 project: 50
    - 2 projects: 80
    - 3+ projects: 100
    """
    if project_count >= 3:
        return 100.0
    elif project_count == 2:
        return 80.0
    elif project_count == 1:
        return 50.0
    return 0.0

def calculate_keyword_density(resume_text, jd_text):
    """
    Calculates candidate resume keyword density against Job Description keywords.
    Extracts nouns/meaningful words from the JD, and matches occurrences in resume.
    """
    if not resume_text or not jd_text:
        return 0.0
        
    # Get unique words from preprocessed JD
    preprocessed_jd = preprocess_text(jd_text)
    jd_words = set([w for w in preprocessed_jd.split() if len(w) > 2])
    
    if not jd_words:
        return 100.0
        
    preprocessed_resume = preprocess_text(resume_text)
    resume_words = preprocessed_resume.split()
    
    if not resume_words:
        return 0.0
        
    # Count occurrences of JD keywords in resume
    match_count = sum(1 for word in resume_words if word in jd_words)
    
    # Keyword overlap ratio
    unique_matches = len(set(resume_words).intersection(jd_words))
    
    # Dense ratio based on unique vocabulary match
    density_score = (unique_matches / len(jd_words)) * 100.0
    return min(density_score, 100.0)

def calculate_skill_match_score(candidate_skills, jd_skills):
    """
    Computes percentage of JD-required skills present in candidate skills.
    """
    if not jd_skills:
        return 100.0
        
    matched = candidate_skills.intersection(jd_skills)
    score = (len(matched) / len(jd_skills)) * 100.0
    return min(score, 100.0)

def calculate_certification_score(candidate_certs, jd_text=""):
    """
    Scores certifications. 
    If JD specifies certification requirements, checks matches.
    Otherwise, gives points for any valid professional certifications found.
    """
    if not candidate_certs:
        # If JD has cert words and candidate has none, 0. Else, baseline 50.
        has_cert_mention_in_jd = False
        for cert in COMMON_CERTIFICATIONS:
            if cert in jd_text.lower():
                has_cert_mention_in_jd = True
                break
        return 0.0 if has_cert_mention_in_jd else 50.0
        
    # If JD specifies certifications
    jd_certs = []
    for cert in COMMON_CERTIFICATIONS:
        if cert in jd_text.lower():
            jd_certs.append(cert.upper())
            
    if jd_certs:
        matched = set(candidate_certs).intersection(set(jd_certs))
        score = (len(matched) / len(jd_certs)) * 100.0
        # If they have other certs too, give a small boost
        if len(candidate_certs) > len(matched):
            score += 10.0
        return min(score, 100.0)
        
    # If JD does not require specific certs, but candidate has them, give high/max score
    return 100.0
