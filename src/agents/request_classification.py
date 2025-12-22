from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.prompts import CLASSIFICATION_PROMPT
from src.schemas.llm import RequestClassificationLLMSchema
from src.schemas.state import Memory


class ClassificationAgent(Agent):
    """
    Service Object Pattern.
    State aware due to
    """
    def __init__(self,
                 client: Instructor | AsyncInstructor,
                 prompt: str | None = None,
                 settings: Settings | None = None):
        super().__init__(client, settings)
        self.prompt = prompt or CLASSIFICATION_PROMPT # TODO maybe put to base

    # TODO pass state
    def solve(self, request: str, memory: Memory) -> RequestClassificationLLMSchema:
        """Classify the incoming request. """



        # noinspection PyTypeChecker
        reply = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=RequestClassificationLLMSchema,
            max_retries=3,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "user", "content": request},
            ],
        )
        memory.append(reply)

        return reply