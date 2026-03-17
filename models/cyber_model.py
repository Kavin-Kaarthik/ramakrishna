from pydantic import BaseModel
from typing import Union

class CyberHygiene(BaseModel):
    """
    Model for storing cybersecurity assessment results.
    """
    ssl_status: str
    domain_age: str
    exposed_files: str
    security_risk: str
