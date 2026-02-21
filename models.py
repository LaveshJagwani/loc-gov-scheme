from pydantic import BaseModel, Field
from typing import Optional, List

class WorkerProfile(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    state: str  # Required
    district: Optional[str] = None
    is_migrant_worker: Optional[bool] = False
    occupation_type: Optional[str] = None
    annual_income: Optional[int] = None
    rural_or_urban: Optional[str] = None
    has_ration_card: Optional[bool] = False
    bpl_status: Optional[bool] = False
    has_aadhaar_linked_mobile: Optional[bool] = False

class Scheme(BaseModel):
    scheme_name: str
    category: Optional[str] = "other" # food / health / employment / insurance / skill / self_employment
    description: Optional[str] = ""
    eligibility_criteria: Optional[str] = ""
    benefits: Optional[str] = ""
    official_source: str
    applicable_state: Optional[str] = "All"
    relevance_score: float = 0.0

class FindSchemesResponse(BaseModel):
    status: str
    total_scraped: int
    matched_schemes: List[Scheme]
