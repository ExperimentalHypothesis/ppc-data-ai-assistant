from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.prompts import PAYMENT_AGENT_PLAN_PROMPT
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

    The flow:
    1. Gather the context (the procedural RAG knowledge)
    2. Call LLM with this context
    3. Get steps to fix
    4. Emit the events to be recorded
    """

    def __init__(
        self,
        client: Instructor | AsyncInstructor,
        prompt: str = PAYMENT_AGENT_PLAN_PROMPT,
        settings: Settings | None = None
    ):
        super().__init__(client, prompt, settings)

    def propose(self, state: GlobalState) -> list[Event]:
        """
        Agent observes the state and proposes facts (events).
        The engine controls their application over time.
        State is the single source of truth.

        State changes when those facts are applied.
        Agents never mutate state directly.

        It happens only in the reducer (via Engine).
        """
        # # TODO maybe remove?
        # if state.get("next_agent") != self.name:
        #     return []

        if "payment_plan" in state:
            return []

        if "rag_documents" not in state:
            return [RagQueryRequestedEvent(query=state["user_request"])]

        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=PaymentPlanLLMOutput,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "system", "content": f"Internal docs:\n{state['rag_documents']}"},
                {"role": "user", "content": state["user_request"]},
            ],
        )

        # prompt + llm derived facts
        return [
            PromptUsedEvent(
                agent_name=self.name,
                prompt_name="PAYMENT_PLAN_PROMPT",
                prompt_version="v1",
                prompt_message=self.prompt,
                model=self.settings.LLM_MODEL
            ),
            PaymentPlanProposedEvent(
                title=llm_output.title,
                steps=llm_output.steps,
                reasoning=llm_output.reasoning,
            ),
            MessageAddedEvent(
                role="assistant",
                content=llm_output.user_message,
            )
        ]


