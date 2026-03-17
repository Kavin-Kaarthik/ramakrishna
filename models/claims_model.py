from pydantic import BaseModel
from typing import List, Union, Any

class StartupClaims(BaseModel):
    """
    Model for storing startup claims extracted from their website.
    """
    company_name: str
    website: str
    founded_year: Union[int, str]
    employees: Union[int, str]
    company_location: str
    product_description: str
    industry: str
    technology: Union[List[str], str]
