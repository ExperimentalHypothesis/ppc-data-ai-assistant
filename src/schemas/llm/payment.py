from pydantic import BaseModel, Field
from typing import Optional, List


class PaymentPlanStepLLM(BaseModel):
    """
    A single remediation step proposed by the LLM.
    This is a *proposal*, not a fact.
    """

    step_id: str = Field(description="Stable identifier for the step")
    description: str = Field(description="What should be done in this step")
    requires_tool: bool = Field(description="Does this step require a system/tool action?")
    tool_name: Optional[str] = Field(
        default=None,
        description="Name of the tool if execution is required",
    )


class PaymentPlanLLMOutput(BaseModel):
    """
    Full remediation plan proposed by the LLM.
    """

    title: str = Field(description="Short title of the remediation plan")
    steps: List[PaymentPlanStepLLM]
    reasoning: str = Field(description="Why this plan applies to the situation")
    user_message: str = Field(
        description="Short, user-facing explanation of the plan in natural language"
    )

