from typing import Literal, List
from pydantic import Field

from src.schemas.events.base import Event
from src.schemas.llm.payment import PaymentPlanStepLLM


class PaymentPlanProposedEvent(Event):
    """
    Immutable fact:
    The system accepted a remediation plan as valid.

    We reuse PaymentPlanStepLLM.
	That’s OK because steps are still descriptive, not executable.
    """

    event_type: Literal["payment_plan_proposed"] = "payment_plan_proposed"

    title: str = Field(description="Short title of the remediation plan")
    steps: List[PaymentPlanStepLLM]
    reasoning: str = Field(description="Why this plan applies to the situation")


"""
    title: str = Field(description="Short title of the remediation plan")
    steps: List[PaymentPlanStepLLM]
    reasoning: str = Field(description="Why this plan applies to the situation")
"""