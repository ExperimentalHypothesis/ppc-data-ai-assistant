from typing import Literal

from src.constants import Domain, UserRequestSeverity
from src.schemas.events.base import Event
from pydantic import Field

class DomainClassifiedEvent(Event):
    """
    What it is:
	•	a fact
	•	recorded in an immutable event log
	•	replayable, auditable, permanent

	“This is what the system accepted as true.”
    """
    event_type: Literal["domain_classified"] = "domain_classified"

    domain: Domain = Field(
        description=f"Service domain identified by the classifier. "
                    f"Options: {Domain.list_with_descriptions()}"
    )
    confidence: int = Field(ge=0, le=100, description="Confidence score from 0-100")
    reasoning: str = Field(description="LLM reasoning for the classification decision")
    severity: UserRequestSeverity = Field(
        description=f"Severity level: {UserRequestSeverity.list_all()}"
    )
