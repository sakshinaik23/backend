import pdfplumber
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

# Load spaCy model (will download if not present)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: spaCy model 'en_core_web_sm' not found. Please run: python -m spacy download en_core_web_sm")
    nlp = None

def extract_text_from_pdf(pdf_path):
    """
    Extract text from PDF file using pdfplumber.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Extracted text as string
    """
    try:
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}")

def preprocess_text(text):
    """
    Preprocess text using spaCy for better NLP processing.
    
    Args:
        text: Raw text string
        
    Returns:
        Preprocessed text string
    """
    if nlp is None:
        # Fallback to simple preprocessing if spaCy is not available
        return text.lower().strip()
    
    doc = nlp(text.lower())
    # Extract tokens that are not stop words and are alphabetic
    tokens = [token.lemma_ for token in doc if not token.is_stop and token.is_alpha]
    return " ".join(tokens)

def calculate_similarity(job_description, resume_text):
    """
    Calculate cosine similarity between job description and resume text.
    
    Args:
        job_description: Job description text
        resume_text: Resume text
        
    Returns:
        Similarity score (0 to 1)
    """
    try:
        # Preprocess texts
        processed_jd = preprocess_text(job_description)
        processed_resume = preprocess_text(resume_text)
        
        # Create TF-IDF vectors
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform([processed_jd, processed_resume])
        
        # Calculate cosine similarity
        similarity_score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        
        # Ensure score is between 0 and 1
        similarity_score = max(0.0, min(1.0, similarity_score))
        
        return round(similarity_score, 4)
    except Exception as e:
        raise Exception(f"Error calculating similarity: {str(e)}")

