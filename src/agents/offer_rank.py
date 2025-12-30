import json
from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.constants import Domain
from src.prompts import OFFER_RANK_AGENT_PROMPT
from src.runtime.state import GlobalState
from src.schemas.events.base import MessageAddedEvent, RagQueryRequestedEvent, Event, PromptUsedEvent

from pydantic import BaseModel, Field
from typing import List

from src.schemas.events.offer_rank import OfferRankDiagnosisProposedEvent, OfferRankSnapshotRequestedEvent
from src.schemas.llm.offer_rank import OfferRankDiagnosisLLMOutput



class OfferRankAgent(Agent):
    """
    A diagnostic agent for complaints about offer ranking.
    Its job:

    “Given a complaint, explain why the system behaved the way it did.”

    That aligns perfectly with:
        •	internal logic documentation
        •	read-only DB access
        •	read-only API calls
        •	customer support workflows

    Given a complaint about offer ranking, determine the most likely root cause and explain whether the behavior is correct, misconfigured, or buggy.
    This yields:
        •	diagnosis
        •	explanation
        •	possible next steps (not execution)

    Phase 0 — Routing guard

    Only act if classification routed here.

    ⸻

    Phase 1 — Ensure conceptual context

    “Do I understand how offer ranking works in general?”

    This is where RAG may be requested, but not hardcoded.

    Agent decides if it needs it.

    ⸻

    Phase 2 — Gather evidence

    “What actually happened for this shop/product?”

    Tool calls:
        •	OfferRank API (read)
        •	OfferRank DB (read)

    ⸻

    Phase 3 — Reasoning & diagnosis

    “Given the algorithm + inputs → output is explained by X”

    ⸻

    Phase 4 — User-facing explanation

    So how does the agent “decide” what to request?
    Deterministically, based on state.
    If a fact is required for reasoning and not present → request it.

    """

    def __init__(self, client, prompt=None, settings=None):
        super().__init__(client, settings)
        self.prompt = prompt or OFFER_RANK_AGENT_PROMPT

    def step(self, state: GlobalState):
        """
        An agent is a state machine over facts.
        That is why there are these ifs.

        That means state must actually change when those events happen.
        That means some events must mutate state.

        """
        if state.get("next_agent") != "OfferRankAgent":
            return []

        # Terminal condition
        if "offer_rank_diagnosis" in state:
            return []

        # First pass → request knowledge
        if "rag_documents" not in state:
            return [RagQueryRequestedEvent(query=state["request"])]

        print(state)
        state["product_id"] = "4a982047-bdcb-5cbd-a0ae-b569651d4539"


        # Phase 2: factual evidence
        if "offer_rank_snapshot" not in state:
            return [OfferRankSnapshotRequestedEvent(product_id=state["product_id"])]

        # Call the LLM and emit events
        events: List[Event] = [
            PromptUsedEvent(
                agent_name=self.__class__.__name__,
                prompt_name="OFFER_RANK_PROMPT",
                prompt_version="v1",
                prompt_message=self.prompt,
                model=self.settings.LLM_MODEL
            )
        ]

        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=OfferRankDiagnosisLLMOutput,
            messages=[
                {"role": "system", "content": OFFER_RANK_AGENT_PROMPT},
                {"role": "system", "content": f"Algorithm docs:\n{state['rag_documents']}"},
                {"role": "system", "content": f"Offer rank snapshot:\n{state['offer_rank_snapshot']}"},
                {"role": "user", "content": state["request"]},
            ],
        )

        events.extend([
            OfferRankDiagnosisProposedEvent(
                root_cause=llm_output.root_cause,
                is_expected_behavior=llm_output.is_expected_behavior,
                reasoning=llm_output.reasoning,
                suggested_next_step=llm_output.suggested_next_step,
            ),
            MessageAddedEvent(
                role="assistant",
                content=llm_output.user_message,
            )
        ])

        return events
