from pydantic import BaseModel
from typing import List, Union

class InnovationMaturity(BaseModel):
    """
    Model for storing the innovation maturity evaluation results.
    """
    technology: Union[List[str], str]
    innovation_stage: str
    enterprise_relevance: str
    compatibility_score: Union[float, str]
