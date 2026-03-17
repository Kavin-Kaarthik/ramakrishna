from bs4 import BeautifulSoup
import re

TECH_KEYWORDS = [
    "AI", "Machine Learning", "NLP", 
    "Blockchain", "Fintech", "Cybersecurity", 
    "Data Analytics", "Cloud Computing", "Cloud"
]

def clean_html_text(html_content: str) -> str:
    """
    Extracts text from HTML and cleans it using basic text processing.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.extract()
        
    text = soup.get_text(separator=" ", strip=True)
    
    # Basic cleaning
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_keywords(text: str) -> list:
    """
    Extracts technology keywords from string matching.
    """
    found = []
    text_lower = text.lower()
    for keyword in TECH_KEYWORDS:
        if keyword.lower() in text_lower:
            found.append(keyword)
    return list(set(found))

