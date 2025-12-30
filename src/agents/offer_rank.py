import json
from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.constants import Domain
from src.prompts import OFFER_RANK_PROMPT
from src.runtime.state import GlobalState
from src.schemas.events.base import MessageAddedEvent, RagQueryRequestedEvent
# from src.schemas.events.offer_rank import OffersRankedEvent


#
# class OfferRankAgent(Agent):
#     def __init__(
#         self,
#         client: Instructor | AsyncInstructor,
#         prompt: str | None = None,
#         settings: Settings | None = None,
#     ):
#         super().__init__(client, settings)
#         self.prompt = prompt or OFFER_RANK_PROMPT
#
#     def solve(self, request: str) -> str:
#         """Handles offer-rank related requests by potentially using tools."""
#
#         # noinspection PyTypeChecker
#         response = self.client.chat.completions.create(
#             model=self.settings.LLM_MODEL,
#             # response_model is removed to allow for tool calls
#             tools=DUMMY_TOOL_SCHEMAS,
#             tool_choice="auto",
#             max_retries=3,
#             messages=[
#                 {"role": "system", "content": self.prompt},
#                 {"role": "user", "content": request},
#             ],
#         )
#
#         response_message = response.choices[0].message
#         tool_calls = response_message.tool_calls
#
#         if tool_calls:
#             # For this demo, we execute the first tool call and return its result.
#             tool_call = tool_calls[0]
#             function_name = tool_call.function.name
#             function_to_call = DUMMY_TOOL_MAPPING[function_name]
#             function_args = json.loads(tool_call.function.arguments)
#
#             # Call the function with the provided arguments
#             function_response = function_to_call(**function_args)
#             return f"[Tool Call] Function: {function_name}, Arguments: {function_args}\n[Tool Response] {function_response}"
#
#         # If no tool was called, return the text response
#         return response_message.content

from pydantic import BaseModel, Field
from typing import List

from src.schemas.events.offer_rank import OfferRankDiagnosisProposedEvent, OfferRankSnapshotRequestedEvent
from src.schemas.llm.offer_rank import OfferRankDiagnosisLLMOutput


class RankedOffer(BaseModel):
    offer_id: str = Field(
        description="Unique identifier of the offer"
    )
    score: float = Field(
        ge=0,
        le=1,
        description="Relative ranking score (0–1)"
    )
    explanation: str = Field(
        description="Why this offer is ranked this way"
    )


class OfferRankingLLMOutput(BaseModel):
    """
    What it is:
    • a proposal
    • produced by an LLM
    • transient and non-deterministic
    • validated before becoming facts
    """

    ranked_offers: List[RankedOffer] = Field(
        description="Offers sorted from best to worst"
    )

    reasoning: str = Field(
        description="Overall reasoning for the ranking"
    )

    user_message: str = Field(
        description="Natural language response shown to the user"
    )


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

“Here’s why CS is seeing this”

	"""
class OfferRankAgent(Agent):
    """
    This version:
	•	does not execute tools
	•	emits events
	•	relies on state
	•	is replay-safe

	Correct tool lifecycle

	Agent observes state
    ↓
    Agent emits ToolCallRequestedEvent
    ↓
    Engine executes tool (side effect)
    ↓
    Engine emits ToolResultReceivedEvent
    ↓
    Reducer stores result in state
    ↓
    Agent runs again
    ↓
    Agent produces business events

    Agents don’t “call tools”.
    Agents declare missing facts.
    The engine resolves them.


    TODO: Design a reusable ToolExecutor registry (very clean next step)


    It does not “choose tools”.
    It decides what information is missing.

    Missing information → request a fact → engine materializes it.


    So how does the agent “decide” what to request?
    Deterministically, based on state.
    If a fact is required for reasoning and not present → request it.

    Tools live in the Engine, not in the agent.
    The mapping is 1:1
    RequestedEvent → Engine execution → ReceivedEvent
    The agent never sees the implementation.

    ---
    Agents detect missing facts
    Engine materializes facts
    Reducer makes facts official
    LLM only explains facts
    ---

    """

    def __init__(self, client, prompt=None, settings=None):
        super().__init__(client, settings)
        self.prompt = prompt or OFFER_RANK_PROMPT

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

        # Phase 3: diagnosis:  LLM reasoning
        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=OfferRankDiagnosisLLMOutput,
            messages=[
                {"role": "system", "content": OFFER_RANK_PROMPT},
                {"role": "system", "content": f"Algorithm docs:\n{state['rag_documents']}"},
                {"role": "system", "content": f"Offer rank snapshot:\n{state['offer_rank_snapshot']}"},
                {"role": "user", "content": state["request"]},
            ],
        )

        return [
            OfferRankDiagnosisProposedEvent(
                root_cause=llm_output.root_cause,
                is_expected_behavior=llm_output.is_expected_behavior,
                reasoning=llm_output.reasoning,
                suggested_next_step=llm_output.suggested_next_step,
            ),
            MessageAddedEvent(
                role="assistant",
                content=llm_output.user_message,
            ),
        ]
