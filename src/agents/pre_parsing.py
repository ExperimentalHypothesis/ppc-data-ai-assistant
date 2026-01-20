from src.agents.base import Agent
from src.config import Settings
from src.prompts import PRE_PARSING_AGENT_PROMPT
from src.runtime.state import GlobalState
from src.schemas.events.base import Event, PromptUsedEvent, NextAgentSelectedEvent
from src.schemas.events.pre_parsed import PreParsedEvent
from src.schemas.llm.pre_parsed import PreParsedLLMOutput
from instructor import Instructor, AsyncInstructor


class PreParsingAgent(Agent):
    """
    Extracts obvious structured signals from user input.
    Domain-agnostic. No routing. No validation.

     Answers only one question:
    “Did the user mention any IDs I can extract?”

    It does not answer:
    •	Is this enough?
    •	What should happen next?
    •	Who needs what?
    """
    def __init__(
        self,
        client: Instructor | AsyncInstructor,
        prompt: str = PRE_PARSING_AGENT_PROMPT,
        settings: Settings | None = None
    ):
        super().__init__(client, prompt, settings)

    def _propose(self, state: GlobalState) -> list[Event]:

        if "product_id" in state or "shop_id" in state:
            return []

        user_request = state["user_request"]

        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=PreParsedLLMOutput,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "user", "content": user_request},
            ],
        )
        return [
            PromptUsedEvent(
                agent_name=self.name,
                prompt_name="PRE_PARSING_PROMPT",
                prompt_version="v1",
                prompt_message=self.prompt,
                model=self.settings.LLM_MODEL,
            ),
            PreParsedEvent(
                product_id=llm_output.product_id,
                shop_id=llm_output.shop_id,
            ),
            NextAgentSelectedEvent(
                next_agent="ClassificationAgent"
            ),
        ]