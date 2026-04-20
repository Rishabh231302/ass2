import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
import logging

logger = logging.getLogger(__name__)

def extract_text_from_url(url: str) -> str:
    """Fetches and extracts plain text from a webpage."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script_or_style in soup(['script', 'style', 'header', 'footer', 'nav']):
            script_or_style.extract()
            
        text = soup.get_text(separator=' ')
        return text
    except Exception as e:
        logger.error(f"Failed to extract text from URL {url}: {e}")
        return ""

def extract_text_from_file(filepath: str) -> str:
    """Extracts text from a .txt or .pdf file."""
    try:
        if filepath.endswith('.txt'):
            with open(filepath, 'r', encoding='utf-8') as file:
                return file.read()
                
        elif filepath.endswith('.pdf'):
            reader = PdfReader(filepath)
            text = ""
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
            return text
        else:
            logger.warning(f"Unsupported file format: {filepath}")
            return ""
            
    except Exception as e:
        logger.error(f"Failed to read file {filepath}: {e}")
        return ""