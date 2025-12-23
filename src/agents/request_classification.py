from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.prompts import CLASSIFICATION_PROMPT
from src.schemas.llm import RequestClassificationLLMSchema
from src.schemas.state import Memory

from src.state.state import GlobalState


# class ClassificationAgent(Agent):
#     """
#     Service Object Pattern.
#     State aware due to
#     """
#     def __init__(self,
#                  client: Instructor | AsyncInstructor,
#                  prompt: str | None = None,
#                  settings: Settings | None = None):
#         super().__init__(client, settings)
#         self.prompt = prompt or CLASSIFICATION_PROMPT # TODO maybe put to base
#
#     # TODO pass state
#     def solve(self, request: str, memory: Memory) -> RequestClassificationLLMSchema:
#         """Classify the incoming request. """
#
#
#
#         # noinspection PyTypeChecker
#         reply = self.client.chat.completions.create(
#             model=self.settings.LLM_MODEL,
#             response_model=RequestClassificationLLMSchema,
#             max_retries=3,
#             messages=[
#                 {"role": "system", "content": self.prompt},
#                 {"role": "user", "content": request},
#             ],
#         )
#         memory.append(reply)
#
#         return reply



class ClassificationAgent(Agent):
    def __init__(self, client, prompt=None, settings=None):
        super().__init__(client, settings)
        self.prompt = prompt or CLASSIFICATION_PROMPT

    def step(self, state: GlobalState) -> dict:
        request = state["request"]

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

        # 🔑 DELTA, NOT STATE
        return {
            "classification": reply.model_dump(),
            "active_domain": reply.domain,
            "messages": [
                {
                    "role": "system",
                    "content": f"Classified as {reply.domain}"
                }
            ]
        }
