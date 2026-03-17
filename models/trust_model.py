from pydantic import BaseModel
from typing import Union, Dict, Any

class TrustScore(BaseModel):
    """
    Model for the final component of the Trust Score Agent.
    """
    startup: str
    trust_score: Union[float, int, str]
    risk_level: str

class StartupHealthCard(BaseModel):
    """
    Model representing the complete final evaluation.
    """
    claims: Dict[str, Any]
    verification: Dict[str, Any]
    innovation: Dict[str, Any]
    cyber_hygiene: Dict[str, Any]
    trust_score: Union[float, int, str]
