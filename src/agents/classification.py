from src.agents.base import Agent
from src.config import Settings
from instructor import Instructor, AsyncInstructor

from src.prompts import CLASSIFICATION_AGENT_PROMPT
from src.runtime.state import GlobalState
from src.schemas.events.base import Event, NextAgentSelectedEvent, MessageAddedEvent, PromptUsedEvent
from src.schemas.events.classification import DomainClassifiedEvent
from src.schemas.llm.classification import ClassificationLLMOutput


class ClassificationAgent(Agent):
    def __init__(
        self,
        client: Instructor | AsyncInstructor,
        prompt: str = CLASSIFICATION_AGENT_PROMPT,
        settings: Settings | None = None,
    ):
        super().__init__(client, prompt, settings)

    def _propose(self, state: GlobalState) -> list[Event]:
        """
        Agent observes the state and proposes facts (events).
        The engine controls their application over time.
        State is the single source of truth.

        State changes when those facts are applied.
        Agents never mutate state directly.

        It happens only in the reducer (via Engine).
        """
        print(f"in ClassificationAgent {state}")

        user_request = state["user_request"]

        # noinspection PyTypeChecker
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=ClassificationLLMOutput,
            max_retries=3,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "user", "content": user_request},
            ],
        )

        # prompt + llm derived facts
        return [
            PromptUsedEvent(
                agent_name=self.name,
                prompt_name="CLASSIFICATION_PROMPT",
                prompt_version="v1",
                prompt_message=self.prompt,
                model=self.settings.LLM_MODEL
            ),
            DomainClassifiedEvent(
                domain=llm_output.domain,
                confidence=llm_output.confidence,
                reasoning=llm_output.reasoning,
                severity=llm_output.severity
            ),
            NextAgentSelectedEvent(
                next_agent=llm_output.domain + "Agent"
            ),
            MessageAddedEvent(
                role="system",
                content=f"Classified as {llm_output.domain}"
            )
        ]



