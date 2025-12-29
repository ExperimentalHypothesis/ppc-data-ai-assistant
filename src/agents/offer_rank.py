import json
from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.constants import Domain
from src.prompts import OFFER_RANK_PROMPT
from src.agents.tools.dummy_tools import DUMMY_TOOL_SCHEMAS, DUMMY_TOOL_MAPPING
from src.runtime.state import GlobalState
from src.schemas.events.base import Event, ToolCallRequestedEvent, MessageAddedEvent
from src.schemas.events.offer_rank import OffersRankedEvent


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
    """

    def __init__(self, client, prompt=None, settings=None):
        super().__init__(client, settings)
        self.prompt = prompt or OFFER_RANK_PROMPT
        self.name = "offer_rank_agent"

    def step(self, state: GlobalState) -> list[Event]:

        # 1. Routing guard
        # if state.get("next_agent") != "offer_rank_agent":
        #     return []
        print("1")
        if state["domain"] != Domain.OFFER_RANK:
            return []
        print("2")

        events: list[Event] = []
        print("3")

        # 2. Ensure required data exists
        if state.get("product_details") is None:
            events.append(
                ToolCallRequestedEvent(
                    tool_name="search_product",
                    arguments={
                        "product_name": "abc",
                    },
                )
            )
            return events

        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=OfferRankingLLMOutput,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "user", "content": state["request"]},
                {
                    "role": "system",
                    "content": f"Product details: {state['product_details']}",
                },
            ],
        )
        print("4")

        # 4. Emit business facts
        events.append(
            OffersRankedEvent(
                ranked_offers=llm_output.ranked_offers,
                reasoning=llm_output.reasoning,
            )
        )

        # 5. Emit UX message
        events.append(
            MessageAddedEvent(
                role="assistant",
                content=llm_output.user_message,
            )
        )

        return events