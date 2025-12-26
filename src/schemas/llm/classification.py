from src.constants import Domain, UserRequestSeverity
from pydantic import BaseModel, Field

class ClassificationLLMOutput(BaseModel):
    """
    What it is:
	•	a proposal
	•	coming from a non-deterministic, untrusted source (LLM)
	•	valid only at inference time

    “This is what the model claims.”
    """

    domain: Domain = Field(
        description=f"Service domain identified by the classifier."
                    f" Options: {Domain.list_with_descriptions()}"
    )
    reasoning: str = Field(description="LLM reasoning for the classification decision")
    confidence: int = Field(ge=0, le=100, description="Confidence score from 0-100")
    severity: UserRequestSeverity = Field(
        description=f"Severity level: {UserRequestSeverity.list_all()}"
    )