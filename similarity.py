from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from preprocessing import preprocess_text
from utils import logger

def fit_tfidf(corpus_texts):
    """
    Fits and returns a TfidfVectorizer on a list of corpus texts.
    Each text is preprocessed prior to fitting.
    """
    logger.info("Fitting TF-IDF Vectorizer on corpus...")
    preprocessed_corpus = []
    for text in corpus_texts:
        if text:
            preprocessed_corpus.append(preprocess_text(text))
            
    if not preprocessed_corpus:
        preprocessed_corpus = [""]
        
    # Use token_pattern to keep +, # and dots if they appear in words
    # Standard: token_pattern=r'(?u)\b\w+\b' or similar
    vectorizer = TfidfVectorizer(token_pattern=r'(?u)\b[a-zA-Z0-9+#\.]+\b')
    vectorizer.fit(preprocessed_corpus)
    return vectorizer

def compute_similarity(vectorizer, jd_text, resume_text):
    """
    Calculates cosine similarity between preprocessed Job Description and Resume text.
    Returns the similarity score normalized from 0.0 to 100.0.
    """
    if not jd_text or not resume_text:
        return 0.0
        
    try:
        prep_jd = preprocess_text(jd_text)
        prep_res = preprocess_text(resume_text)
        
        if not prep_jd.strip() or not prep_res.strip():
            return 0.0
            
        # Vectorize both texts
        vectors = vectorizer.transform([prep_jd, prep_res])
        
        # Calculate Cosine Similarity
        sim_matrix = cosine_similarity(vectors[0:1], vectors[1:2])
        sim_score = float(sim_matrix[0][0])
        
        # Convert to 0-100 scale
        score = sim_score * 100.0
        return min(max(score, 0.0), 100.0)
        
    except Exception as e:
        logger.error(f"Failed to calculate similarity: {e}")
        return 0.0
