import whois
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def get_domain_info(domain: str) -> dict:
    """
    Gets the domain creation date using the local python-whois library.
    """
    try:
        domain_info = whois.whois(domain)
        creation_date = domain_info.creation_date
        
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
            
        return {
            "creation_date": str(creation_date) if creation_date else "Not Found"
        }
    except Exception as e:
        logger.error(f"Error calling Whois API: {e}")
        return {
            "creation_date": "Not Found"
        }

def calculate_domain_age(creation_date: str) -> str:
    """Calculates age based on creation date string"""
    if not creation_date or creation_date in ["Not Found", "Unknown"]:
        return "Unknown"
    
    try:
        dt = datetime.fromisoformat(str(creation_date))
        
        # Check if dt is offset-aware
        if dt.tzinfo is not None:
            now = datetime.now(dt.tzinfo)
        else:
            now = datetime.now()
            
        age_days = (now - dt).days
        years = age_days // 365
        
        if years == 0:
            if age_days < 30:
                return "< 1 month"
            return f"{age_days // 30} months"
        
        return f"{years} years"
    except Exception as e:
        logger.warning(f"Could not parse creation date to calculate age: {e}")
        return "Unknown"

