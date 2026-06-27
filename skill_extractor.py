import re
from config import SKILL_CATEGORIES, COMMON_CERTIFICATIONS

class SkillExtractor:
    """
    SkillExtractor uses pattern matching to extract and categorize skills from text.
    It can be serialized and loaded using joblib.
    """
    def __init__(self, skill_categories=None):
        self.skill_categories = skill_categories or SKILL_CATEGORIES

    def extract_skills(self, text):
        """
        Extracts skills from the input text and categorizes them.
        Returns:
            - categorized_skills: dict of list of strings, mapped by category name.
            - all_skills_set: set of all matched skills.
        """
        if not text or not isinstance(text, str):
            return {cat: [] for cat in self.skill_categories.keys()}, set()
            
        text_lower = text.lower()
        categorized_skills = {}
        all_skills_set = set()
        
        for category, skill_list in self.skill_categories.items():
            matched_in_category = []
            for skill in skill_list:
                # Compile regex to match skill as a whole word, 
                # taking care of special characters like C++, C#, .NET
                skill_escaped = re.escape(skill)
                
                # If skill ends in special character, word boundary \b doesn't work at the end
                if skill.endswith('++') or skill.endswith('#'):
                    pattern = r'(?:\b)' + skill_escaped + r'(?:\b|(?=\s)|(?=[,;.]|$))'
                # If skill starts with a dot like .net
                elif skill.startswith('.'):
                    pattern = r'(?:^|\s|[,;])' + skill_escaped + r'(?:\b)'
                else:
                    pattern = r'\b' + skill_escaped + r'\b'
                
                if re.search(pattern, text_lower):
                    matched_in_category.append(skill)
                    all_skills_set.add(skill)
            
            # Remove duplicates and sort
            categorized_skills[category] = sorted(list(set(matched_in_category)))
            
        return categorized_skills, all_skills_set

    def extract_certifications(self, text):
        """
        Extracts certifications from the input text using regex matching.
        """
        if not text or not isinstance(text, str):
            return []
            
        text_lower = text.lower()
        matched_certs = []
        
        for cert in COMMON_CERTIFICATIONS:
            cert_escaped = re.escape(cert)
            pattern = r'\b' + cert_escaped + r'\b'
            if re.search(pattern, text_lower):
                matched_certs.append(cert.upper())
                
        return sorted(list(set(matched_certs)))
