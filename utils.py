import pdfplumber
import re
import spacy
from collections import Counter

# Load spacy model (will be loaded once by the app)
# nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(pdf_file):
    """
    Extracts text from a file-like object (uploaded PDF).
    """
    text = ""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        return str(e)
    return text

def clean_text(text):
    """
    Basic text cleaning pipeline.
    """
    # Remove special characters but keep punctuation that might be relevant for structure
    # Actually, for NLP, we often want to remove most non-alphanumeric chars
    # but let's keep it simple: normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text
