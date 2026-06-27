import os
import sys
import logging
import subprocess

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("AI_Resume_Screener")

def check_and_download_resources():
    """
    Checks if required NLTK resources and SpaCy models are installed.
    Downloads them if they are missing.
    """
    logger.info("Checking NLP pipeline dependencies (NLTK and SpaCy)...")
    
    # 1. Check and download NLTK resources
    try:
        import nltk
    except ImportError:
        logger.error("NLTK is not installed. Please make sure requirements are installed.")
        return
        
    nltk_resources = {
        "corpora/stopwords": "stopwords",
        "tokenizers/punkt": "punkt",
        "corpora/wordnet": "wordnet",
        "corpora/omw-1.4": "omw-1.4"
    }
    
    for resource_path, resource_name in nltk_resources.items():
        try:
            nltk.data.find(resource_path)
            logger.info(f"NLTK resource '{resource_name}' is already available.")
        except LookupError:
            logger.info(f"NLTK resource '{resource_name}' not found. Downloading...")
            try:
                nltk.download(resource_name, quiet=True)
                logger.info(f"Successfully downloaded NLTK resource '{resource_name}'.")
            except Exception as e:
                logger.error(f"Failed to download NLTK resource '{resource_name}': {e}")

    # 2. Check and download SpaCy model
    try:
        import spacy
    except ImportError:
        logger.error("SpaCy is not installed. Please make sure requirements are installed.")
        return

    model_name = "en_core_web_sm"
    try:
        spacy.load(model_name)
        logger.info(f"SpaCy model '{model_name}' is already available.")
    except OSError:
        logger.info(f"SpaCy model '{model_name}' not found. Downloading...")
        try:
            # Run spacy download via the active python executable
            subprocess.check_call([sys.executable, "-m", "spacy", "download", model_name])
            logger.info(f"Successfully downloaded SpaCy model '{model_name}'.")
        except Exception as e:
            logger.error(f"Failed to download SpaCy model '{model_name}': {e}")
            logger.info("Attempting NLTK lemmatizer fallback if SpaCy fails in preprocessing.")

if __name__ == "__main__":
    check_and_download_resources()
