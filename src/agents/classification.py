from src.agents.base import Agent
from src.config import settings
from src.prompts import CLASSIFICATION_PROMPT

from src.runtime.state import GlobalState
from src.schemas.events.base import Event, NextAgentSelectedEvent, MessageAddedEvent, PromptUsedEvent
from src.schemas.events.classification import DomainClassifiedEvent
from src.schemas.llm.classification import ClassificationLLMOutput


class ClassificationAgent(Agent):
    def __init__(self, client, prompt=None, settings=None):
        super().__init__(client, settings)
        self.prompt = prompt or CLASSIFICATION_PROMPT

    def step(self, state: GlobalState) -> list[Event]:
        request = state["user_request"]

        llm_output = None

        try:
            # noinspection PyTypeChecker
            llm_output = self.client.chat.completions.create(
                model=self.settings.LLM_MODEL,
                response_model=ClassificationLLMOutput,
                max_retries=3,
                messages=[
                    {"role": "system", "content": self.prompt},
                    {"role": "user", "content": request},
                ],
            )
        except Exception as e:
            print(e)

        """
        Agents emits events (facts) sometimes 1, sometimes more
        
        An event is:
        
        One immutable fact that became true at a moment in time.
        
        It is not:
            •	“the result of an agent”
            •	“the return value of a function”
            •	“a step in a pipeline”
        
        Agents observe state + input, then propose facts.
        """

        return [
            # This is the infra-level truth.
            PromptUsedEvent(
                agent_name=self.__class__.__name__,
                prompt_name="CLASSIFICATION_PROMPT",
                prompt_version="v1",
                prompt_message=self.prompt,
                model=settings.LLM_MODEL
            ),

            # This is a domain/business-level truth.
            DomainClassifiedEvent(
                domain=llm_output.domain,
                confidence=llm_output.confidence,
                reasoning=llm_output.reasoning,
                severity=llm_output.severity
            ),

            # This is branching logic truth.
            NextAgentSelectedEvent(
                next_agent=llm_output.domain + "Agent"
            ),

            # This is conversation state, not reasoning. May be used in UX or turned off
            MessageAddedEvent(
                role="system",
                content=f"Classified as {llm_output.domain}"
            )
        ]



