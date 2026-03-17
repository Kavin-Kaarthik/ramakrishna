import logging
from models.cyber_model import CyberHygiene
from services.security_service import check_ssl, check_exposed_files, evaluate_security_risk
from services.domain_service import get_domain_info, calculate_domain_age
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

def extract_domain(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc if parsed.netloc else parsed.path.split('/')[0]

def evaluate_cyber_hygiene(startup_url: str) -> CyberHygiene:
    """
    Agent 4: Assesses cybersecurity hygiene of the startup's website.
    """
    logger.info(f"Agent 4: Evaluating cyber hygiene for {startup_url}")
    
    # 1. SSL Status
    ssl_status = check_ssl(startup_url)
    
    # 2. Extract Domain and Domain Age
    domain = extract_domain(startup_url)
    domain_info = get_domain_info(domain)
    creation_date = domain_info.get("creation_date", "Not Found")
    domain_age = calculate_domain_age(creation_date)
    
    # 3. Exposed Files
    exposed_files = check_exposed_files(startup_url)
    
    # 4. Security Risk
    security_risk = evaluate_security_risk(ssl_status, exposed_files)
    
    return CyberHygiene(
        ssl_status=ssl_status,
        domain_age=domain_age,
        exposed_files=exposed_files,
        security_risk=security_risk
    )
