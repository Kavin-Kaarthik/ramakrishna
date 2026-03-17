import logging
from models.claims_model import StartupClaims
from models.innovation_model import InnovationMaturity
from services.github_service import search_github_repos
from utils.text_processing import extract_keywords

logger = logging.getLogger(__name__)

def evaluate_innovation(startup_url: str, claims: StartupClaims, html_text: str = "") -> InnovationMaturity:
    """
    Agent 3: Evaluates innovation maturity based on technology keywords and GitHub activity.
    """
    logger.info(f"Agent 3: Evaluating innovation for {claims.company_name}")
    
    # 1. Extract keywords
    # If LLM didn't find tech, or we want more, extract with spaCy
    tech_keywords = claims.technology
    if not isinstance(tech_keywords, list) or len(tech_keywords) == 0 or tech_keywords == ["Not Found"]:
        if html_text:
             tech_keywords = extract_keywords(html_text)
        else:
             tech_keywords = ["Not Found"]
             
    # 2. Search GitHub
    github_stats = search_github_repos(tech_keywords if isinstance(tech_keywords, list) else [tech_keywords])
    activity_score = github_stats.get("activity_score", 0.0)
    
    # 3. Determine Stage
    if activity_score > 80:
        stage = "Scale"
    elif activity_score > 40:
        stage = "Product"
    elif activity_score > 10:
        stage = "Prototype"
    else:
        stage = "Concept"
        
    return InnovationMaturity(
        technology=tech_keywords,
        innovation_stage=stage,
        enterprise_relevance=claims.industry, # Simplified mapping
        compatibility_score=activity_score
    )
