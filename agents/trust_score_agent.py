import logging
from models.claims_model import StartupClaims
from models.verification_model import VerificationResult
from models.innovation_model import InnovationMaturity
from models.cyber_model import CyberHygiene
from models.trust_model import TrustScore
from utils.scoring_utils import calculate_trust_score, get_risk_level

logger = logging.getLogger(__name__)

def evaluate_trust_score(
    claims: StartupClaims, 
    verification: VerificationResult, 
    innovation: InnovationMaturity, 
    cyber: CyberHygiene
) -> TrustScore:
    """
    Agent 5: Generates final reliability score from the outputs of all previous agents.
    """
    logger.info(f"Agent 5: Calculating final trust score for {claims.company_name}")
    
    v_score = verification.verification_score if isinstance(verification.verification_score, (int, float)) else 0
    i_score = innovation.compatibility_score if isinstance(innovation.compatibility_score, (int, float)) else 0
    
    c_score = 100
    if cyber.ssl_status != "Valid":
        c_score -= 50
    if cyber.security_risk == "High":
        c_score -= 30
    if cyber.exposed_files != "None":
        c_score -= 20
        
    final_score = calculate_trust_score(v_score, i_score, max(0, c_score))
    risk_level = get_risk_level(final_score)
    
    return TrustScore(
        startup=claims.company_name,
        trust_score=final_score,
        risk_level=risk_level
    )
