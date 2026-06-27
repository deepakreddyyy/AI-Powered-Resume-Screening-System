import os
import re
import pypdf
import docx
from pdfminer.high_level import extract_text as pdfminer_extract_text
from utils import logger
from preprocessing import get_spacy_nlp

def extract_text_from_pdf(file_path):
    """
    Extracts raw text from a PDF file using pypdf, 
    with a fallback to pdfminer.six if pypdf fails.
    """
    text = ""
    try:
        # First attempt with pypdf
        with open(file_path, 'rb') as f:
            reader = pypdf.PdfReader(f)
            # Check if pdf is encrypted
            if reader.is_encrypted:
                try:
                    reader.decrypt("")
                except Exception as dec_err:
                    logger.warning(f"PDF is encrypted and decryption failed: {dec_err}")
            
            for page_num in range(len(reader.pages)):
                page_text = reader.pages[page_num].extract_text()
                if page_text:
                    text += page_text + "\n"
        
        # If extracted text is very short/empty, try fallback to pdfminer
        if not text.strip():
            logger.info(f"PyPDF extracted empty text from {file_path}. Trying pdfminer.six...")
            text = pdfminer_extract_text(file_path)
            
    except Exception as e:
        logger.warning(f"PyPDF failed to parse {file_path}: {e}. Retrying with pdfminer.six...")
        try:
            text = pdfminer_extract_text(file_path)
        except Exception as e_miner:
            logger.error(f"Failed to parse PDF with both PyPDF and pdfminer for {file_path}: {e_miner}")
            text = ""
            
    return text

def extract_text_from_docx(file_path):
    """
    Extracts raw text from a DOCX file using python-docx.
    """
    text = ""
    try:
        doc = docx.Document(file_path)
        # Extract from paragraphs
        for para in doc.paragraphs:
            if para.text:
                text += para.text + "\n"
        # Extract from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text:
                        text += cell.text + " "
                text += "\n"
    except Exception as e:
        logger.error(f"Failed to parse DOCX file {file_path}: {e}")
        text = ""
    return text

def extract_text_from_txt(file_path):
    """
    Extracts raw text from a TXT file, checking multiple encodings.
    """
    encodings = ['utf-8', 'latin-1', 'cp1252', 'utf-16']
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
        except Exception as e:
            logger.error(f"Failed to read TXT file {file_path} with encoding {encoding}: {e}")
            break
    logger.error(f"Could not read TXT file {file_path} with any supported encoding.")
    return ""

def load_resume(file_path):
    """
    Load resume text from file_path. Resolves type and routes to correct parser.
    """
    if not os.path.exists(file_path):
        logger.error(f"File path does not exist: {file_path}")
        return ""
        
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    if ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    elif ext == ".docx":
        text = extract_text_from_docx(file_path)
    elif ext in [".txt", ".rtf"]:
        text = extract_text_from_txt(file_path)
    else:
        logger.error(f"Unsupported file type: {ext} for file {file_path}")
        text = ""
        
    return text

def extract_email(text):
    """
    Extract email address using regex.
    """
    email_regex = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
    match = re.search(email_regex, text)
    return match.group(0) if match else "Not Found"

def extract_phone(text):
    """
    Extract phone number using regex.
    """
    # Pattern to match standard formats like: 123-456-7890, +1 123 456 7890, (123) 456-7890, etc.
    phone_regex = r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'
    match = re.search(phone_regex, text)
    return match.group(0) if match else "Not Found"

def extract_name(text, file_name):
    """
    Heuristically extracts candidate name from resume text.
    First tries SpaCy NER Person tag in the top lines.
    Then falls back to the first non-empty line of text.
    If all fails, cleans and returns the file name.
    """
    # Default name from filename
    base_name = os.path.splitext(os.path.basename(file_name))[0]
    # Clean filename (e.g. "John_Doe_Resume" -> "John Doe")
    fallback_name = re.sub(r'[-_\s]+(resume|cv|bio|profile|ranking|screener)?$', '', base_name, flags=re.IGNORECASE)
    fallback_name = fallback_name.replace('_', ' ').replace('-', ' ').strip().title()
    if not fallback_name:
        fallback_name = "Candidate"

    if not text.strip():
        return fallback_name

    # Split text into lines and clean
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if not lines:
        return fallback_name

    # Let's inspect the first 4 lines for names using SpaCy NER
    nlp = get_spacy_nlp()
    if nlp is not None:
        try:
            # Join first 4 lines
            header_text = " \n ".join(lines[:4])
            doc = nlp(header_text)
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    # Clean up the name string
                    name = ent.text.strip().replace('\n', ' ')
                    # Basic checks: should be 2-3 words, no numbers, not too long
                    name_words = name.split()
                    if 1 < len(name_words) <= 3 and not any(char.isdigit() for char in name) and len(name) < 40:
                        # Ignore common label strings
                        if not any(lbl in name.lower() for lbl in ["resume", "curriculum", "vitae", "summary", "experience"]):
                            return name.title()
        except Exception as e:
            logger.error(f"SpaCy name extraction failed: {e}")

    # Regex heuristic fallback: Look at the first line
    # Often, names are at the very top. Let's make sure it contains only letters and spaces, and is short.
    for line in lines[:2]:
        line_clean = re.sub(r'\s+', ' ', line).strip()
        words = line_clean.split()
        if 1 < len(words) <= 4 and all(word.isalpha() or word in ['.', ','] for word in words):
            # Check length and discard if it matches common words
            if len(line_clean) < 40 and not any(lbl in line_clean.lower() for lbl in ["resume", "curriculum", "vitae", "summary", "contact"]):
                return line_clean.title()

    return fallback_name

def extract_resume_information(file_path):
    """
    Extracts text and parses basic metadata (name, email, phone) from resume.
    """
    text = load_resume(file_path)
    file_name = os.path.basename(file_path)
    if not text:
        return {
            "name": extract_name("", file_name),
            "email": "Not Found",
            "phone": "Not Found",
            "text": ""
        }
    
    return {
        "name": extract_name(text, file_name),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "text": text
    }
