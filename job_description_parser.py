import os
import re
from resume_parser import load_resume
from utils import logger

def parse_jd_experience(text):
    """
    Extracts required years of experience from the JD using regex patterns.
    Looks for phrases like '3+ years of experience', 'minimum 5 years', etc.
    Returns the maximum/average years found, or a default (e.g., 0).
    """
    if not text:
        return 0
        
    text_lower = text.lower()
    # Search for patterns like "X+ years", "X years", "X-Y years" near "experience"
    patterns = [
        r'(\d+)\s*\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:relevant\s*)?experience',
        r'(?:minimum|at\s+least|require[ds])\s*(\d+)\s*(?:years?|yrs?)',
        r'(\d+)\s*(?:years?|yrs?)\s*(?:of\s*)?experience\s*required',
        r'(\d+)\s*(?:years?|yrs?)\s*(?:in|with)\b'
    ]
    
    years = []
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            try:
                val = int(m)
                if val < 20: # Sanity check: experience requirements are usually < 20 years
                    years.append(val)
            except ValueError:
                continue
                
    if years:
        # Take the maximum of detected years as the requirement
        return max(years)
    return 0

def parse_jd_education(text):
    """
    Extracts the minimum/required education level from the JD.
    Checks for presence of degree keywords and returns the corresponding standard level.
    """
    if not text:
        return "none"
        
    from config import DEGREE_MAP, EDUCATION_LEVELS
    text_lower = text.lower()
    
    matched_levels = []
    # Search for degree terms in JD
    # We want to check if terms like "bachelor", "master", "phd" are present
    for degree_term, standard_level in DEGREE_MAP.items():
        # Match whole words to avoid sub-string matches
        pattern = r'\b' + re.escape(degree_term) + r'\b'
        if re.search(pattern, text_lower):
            matched_levels.append(standard_level)
            
    if matched_levels:
        # Return the level with the highest education score found in the JD (conservative/required level)
        # Sort based on EDUCATION_LEVELS score
        matched_levels.sort(key=lambda lvl: EDUCATION_LEVELS.get(lvl, 0), reverse=True)
        # Note: If both Master and Bachelor are mentioned, we typically take Master as the preferred,
        # but let's take the highest or the first found. Let's take the highest.
        return matched_levels[0]
        
    return "none"

def extract_job_description(source):
    """
    Loads and parses job description text from a file path or direct text string.
    Returns a dictionary of raw text and parsed requirements.
    """
    raw_text = ""
    # Check if source is a file path that exists
    if isinstance(source, str) and os.path.exists(source):
        logger.info(f"Loading Job Description from file: {source}")
        raw_text = load_resume(source) # load_resume is general file reader
    elif isinstance(source, str):
        # Treat source directly as the JD text
        raw_text = source
    else:
        logger.error("Job Description source is empty or invalid.")
        raw_text = ""
        
    if not raw_text.strip():
        return {
            "text": "",
            "required_experience": 0,
            "required_education": "none"
        }
        
    required_exp = parse_jd_experience(raw_text)
    required_ed = parse_jd_education(raw_text)
    
    return {
        "text": raw_text,
        "required_experience": required_exp,
        "required_education": required_ed
    }
