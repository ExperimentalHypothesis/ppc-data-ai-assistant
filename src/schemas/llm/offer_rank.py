from typing import Optional

from pydantic import  BaseModel

class OfferRankDiagnosisLLMOutput(BaseModel):
    root_cause: str
    is_expected_behavior: bool
    reasoning: str
    user_message: str
    suggested_next_step: Optional[str]

