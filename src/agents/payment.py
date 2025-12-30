from typing import List

# noinspection PyTypeChecker

from src.agents.base import Agent
from src.constants import Domain
from src.prompts import PAYMENT_PLAN_PROMPT
from src.runtime.state import GlobalState
from src.schemas.events.base import Event, MessageAddedEvent, RagQueryRequestedEvent, PromptUsedEvent
from src.schemas.events.payment import PaymentPlanProposedEvent
from src.schemas.llm.payment import PaymentPlanLLMOutput


class PaymentAgent(Agent):
    """
    PaymentAgent responsibilities:
    - interpret payment-related issues
    - synthesize a remediation plan
    - emit immutable plan event

    It will:
	• NOT execute tools directly
	• NOT modify state directly
	• ONLY emit facts (events)

    Flow:
       User request
       ↓
    ClassificationAgent
       → DomainClassifiedEvent
       ↓
    PaymentAgent (1st pass)
       Checks for RAG results in state. If missing:
       → ToolCallRequestedEvent(tool_name='confluence_rag_search', ...)
       ↓
    Engine executes RAG search
       → ToolResultReceivedEvent
       ↓
    Reducer adds results to state
       ↓
    PaymentAgent (2nd pass)
       Uses RAG results as context for LLM call
       → PaymentPlanProposedEvent
       → MessageAddedEvent (not implemented yet)
    """

    def __init__(self, client, prompt=None, settings=None):
        super().__init__(client, settings)
        self.prompt = prompt or PAYMENT_PLAN_PROMPT

    def step(self, state: GlobalState) -> list[Event]:
        if state.get("domain") != Domain.PAYMENT:
            return []

        # Terminal condition
        if "payment_plan" in state:
            return []

        # First pass → request knowledge
        if "rag_documents" not in state:
            return [
                RagQueryRequestedEvent(
                    query=state["request"],
                    top_k=5,
                )
            ]

        # Second pass → reason
        context = "\n\n".join(
            doc["content"] for doc in state["rag_documents"]
        )

        # Call the LLM and emit events
        events: List[Event] = [
            PromptUsedEvent(
                agent_name=self.__class__.__name__,
                prompt_name="PAYMENT_PLAN_PROMPT",
                prompt_version="v1",
                prompt_message=self.prompt,
                model=self.settings.LLM_MODEL
            )
        ]

        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=PaymentPlanLLMOutput,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "system", "content": f"Internal docs:\n{context}"},
                {"role": "user", "content": state["request"]},
            ],
        )

        events.extend([
            PaymentPlanProposedEvent(
                title=llm_output.title,
                steps=llm_output.steps,
                reasoning=llm_output.reasoning,
            ),
            MessageAddedEvent(
                role="assistant",
                content=llm_output.user_message,
            ),
        ])

        return events

