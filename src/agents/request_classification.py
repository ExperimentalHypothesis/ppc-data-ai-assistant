from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.prompts import CLASSIFICATION_PROMPT
from src.schemas.llm import RequestClassificationLLMSchema
from src.state.state import GlobalState

class ClassificationAgent(Agent):
    def __init__(self, client, prompt=None, settings=None):
        super().__init__(client, settings)
        self.prompt = prompt or CLASSIFICATION_PROMPT

    def step(self, state: GlobalState) -> dict:
        request = state["request"]

        reply = None

        try:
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
        except Exception as e:
            print(e)

        # 🔑 DELTA, NOT STATE ## NEED MORE EXPLAINATION
        # TODO fix ?? pydantic model -- misto classification bych mohl dat result ?? toto nevim jak spravne zabalit
        return {
            "classification": reply.model_dump(),
            "domain": reply.domain,
            "messages": [
                {
                    "role": "system",
                    "content": f"Classified as {reply.domain}"
                }
            ]
        }
