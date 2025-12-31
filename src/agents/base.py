from abc import ABC
from instructor import Instructor, AsyncInstructor

from src.config import Settings
from src.runtime.state import GlobalState
from src.schemas.events.base import Event


class Agent(ABC):
    def __init__(
        self,
        client: Instructor | AsyncInstructor,
        prompt: str,
        settings: Settings | None = None,
    ):
        self.client = client
        self.prompt = prompt
        self.settings = settings or Settings()

    def propose(self, state: GlobalState) -> list[Event]:
        raise NotImplementedError

    @property
    def name(self):
        return self.__class__.__name__