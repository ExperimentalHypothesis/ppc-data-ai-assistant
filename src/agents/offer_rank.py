import json
from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.prompts import OFFER_RANK_AGENT_PROMPT
from src.runtime.state import GlobalState
from src.schemas.events.base import MessageAddedEvent, RagQueryRequestedEvent, Event, PromptUsedEvent

from typing import List

from src.schemas.events.offer_rank import OfferRankDiagnosisProposedEvent, OfferRankSnapshotRequestedEvent
from src.schemas.llm.offer_rank import OfferRankDiagnosisLLMOutput



class OfferRankAgent(Agent):
    """
    A diagnostic agent for complaints about offer ranking.
    Its job:

    “Given a complaint, explain why the system behaved the way it did.”

    It will:
	• NOT execute tools directly
	• NOT modify state directly
	• ONLY emit facts (events)

    The flow:
    1. Gather the context (RAG knowledge + DB/API/Mongo data)
    2. Call LLM with this context
    3. Get diagnostic answer
    4. Emit the events to be recorded
    """

    def __init__(
        self,
        client: Instructor | AsyncInstructor,
        prompt: str = OFFER_RANK_AGENT_PROMPT,
        settings: Settings | None = None
    ):
        super().__init__(client, prompt, settings)
        # self.prompt = prompt or OFFER_RANK_AGENT_PROMPT

    def propose(self, state: GlobalState):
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

        # Terminal condition
        if "offer_rank_diagnosis" in state:
            return []

        if "rag_documents" not in state:
            return [RagQueryRequestedEvent(query=state["user_request"])]

        # TODO read product id from state!!
        if "offer_rank_snapshot" not in state:
            return [OfferRankSnapshotRequestedEvent(product_id=state["product_id"])]

        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=OfferRankDiagnosisLLMOutput,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "system", "content": f"Internal docs:\n{state['rag_documents']}"},
                {"role": "system", "content": f"Offer rank snapshot:\n{state['offer_rank_snapshot']}"},
                {"role": "user", "content": state["user_request"]},
            ],
        )

        # prompt + llm derived facts
        return [
            PromptUsedEvent(
                agent_name=self.name,
                prompt_name="OFFER_RANK_PROMPT",
                prompt_version="v1",
                prompt_message=self.prompt,
                model=self.settings.LLM_MODEL
            ),
            OfferRankDiagnosisProposedEvent(
                root_cause=llm_output.root_cause,
                is_expected_behavior=llm_output.is_expected_behavior,
                reasoning=llm_output.reasoning,
                suggested_next_step=llm_output.suggested_next_step,
            ),
            MessageAddedEvent(
                role="assistant",
                content=llm_output.root_cause,
            )
        ]

