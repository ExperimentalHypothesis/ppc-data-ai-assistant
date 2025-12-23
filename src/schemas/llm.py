from pydantic import BaseModel, Field

from src.constants import Domain, UserRequestSeverity


class RequestClassificationLLMSchema(BaseModel):
    """Schema for Classification Agent output."""

    domain: Domain = Field(
        description=f"Service domain identified by the classifier. Options: {Domain.list_with_descriptions()}"
    )
    reasoning: str = Field(description="LLM reasoning for the classification decision")
    confidence: int = Field(ge=0, le=100, description="Confidence score from 0-100")
    severity: UserRequestSeverity = Field(
        description=f"Severity level: {UserRequestSeverity.list_all()}"
    )


class OfferRankLLMSchema(BaseModel):
    """Schema for Offer Rank Agent output."""

    reply: str = Field(description="The reply from the LLM")
    reasoning: str = Field(description="LLM reasoning for the reply")
    confidence: int = Field(
        ge=0,
        le=100,
        description="Confidence score from 0-100 about the reply correctness",
    )
