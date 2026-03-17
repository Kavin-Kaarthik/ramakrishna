from pydantic import BaseModel
from typing import List, Union

class VerificationResult(BaseModel):
    """
    Model for storing the results of verifying a startup's claims.
    """
    verification_score: Union[float, str]
    evidence: List[str]
    risks: List[str]
