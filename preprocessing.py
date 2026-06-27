import re
import string
import nltk
import spacy
from utils import logger

# Lazy load spacy model
_nlp = None

def get_spacy_nlp():
    global _nlp
    if _nlp is None:
        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("SpaCy model 'en_core_web_sm' not found. Preprocessing will attempt auto-download or fallback to NLTK.")
            try:
                import subprocess
                import sys
                subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
                _nlp = spacy.load("en_core_web_sm")
            except Exception as e:
                logger.error(f"Could not download SpaCy model 'en_core_web_sm': {e}. NLTK fallback will be used.")
    return _nlp

def preprocess_text(text):
    """
    Performs standard NLP preprocessing on the input text:
    1. Lowercasing
    2. Tokenization
    3. Punctuation removal (while preserving chars like +, #, . for programming languages/frameworks)
    4. Stopwords removal
    5. Lemmatization
    6. Number removal (digit tokens)
    7. Text normalization
    """
    if not text or not isinstance(text, str):
        return ""
    
    # 1. Lowercase and normalize whitespace
    text = text.lower()
    text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Try using SpaCy for parsing, lemmatization, and stopword/punctuation removal
    nlp = get_spacy_nlp()
    if nlp is not None:
        try:
            doc = nlp(text)
            processed_tokens = []
            for token in doc:
                # Filter out pure whitespace, punctuation, stop words, and numbers
                if not token.is_space and not token.is_punct and not token.is_stop and not token.is_digit:
                    lemma = token.lemma_.strip()
                    # Clean punctuation from token edges except + and #
                    # e.g., "python," -> "python"
                    lemma = re.sub(r'^[^a-zA-Z0-9+#]+|[^a-zA-Z0-9+#]+$', '', lemma)
                    if lemma and not lemma.isdigit() and len(lemma) > 1:
                        processed_tokens.append(lemma)
            return " ".join(processed_tokens)
        except Exception as e:
            logger.error(f"SpaCy preprocessing failed, using NLTK fallback. Error: {e}")
            
    # Fallback preprocessing using NLTK
    try:
        from nltk.corpus import stopwords
        from nltk.stem import WordNetLemmatizer
        from nltk.tokenize import word_tokenize
        
        # Ensure NLTK packages are downloaded
        try:
            nltk.data.find("corpora/stopwords")
            nltk.data.find("tokenizers/punkt")
            nltk.data.find("corpora/wordnet")
        except LookupError:
            nltk.download("stopwords", quiet=True)
            nltk.download("punkt", quiet=True)
            nltk.download("wordnet", quiet=True)
            
        # Punctuation translation - replace standard punctuation with spaces
        # except for '+', '#', '.' which are important for IT/software skills
        keep_chars = "+#."
        remove_chars = "".join([c for c in string.punctuation if c not in keep_chars])
        cleaned_text = text.translate(str.maketrans(remove_chars, ' ' * len(remove_chars)))
        
        # Tokenize
        tokens = word_tokenize(cleaned_text)
        
        # Load stopwords
        stop_words = set(stopwords.words("english"))
        lemmatizer = WordNetLemmatizer()
        
        processed_tokens = []
        for token in tokens:
            token = token.strip()
            # Remove digits and check if token is in stopwords or is single char
            if token not in stop_words and not token.isdigit() and len(token) > 1:
                lemma = lemmatizer.lemmatize(token)
                # Trim special chars from edges
                lemma = re.sub(r'^[^a-zA-Z0-9+#]+|[^a-zA-Z0-9+#]+$', '', lemma)
                if lemma and not lemma.isdigit():
                    processed_tokens.append(lemma)
        return " ".join(processed_tokens)
        
    except Exception as e:
        logger.error(f"NLTK fallback preprocessing failed. Returning simple cleaned text. Error: {e}")
        # Simplest regex backup preprocessing
        cleaned = re.sub(r'[^a-z0-9\s+#\.]', ' ', text)
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        tokens = cleaned.split()
        return " ".join([t for t in tokens if len(t) > 1 and not t.isdigit()])
