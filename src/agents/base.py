from abc import ABC, abstractmethod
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
        # Hard invariant: only active agent may run
        # The active agent is selected by state, not by code structure.
        if state.get("next_agent") != self.name:
            return []

        return self._propose(state)

    @abstractmethod
    def _propose(self, state: GlobalState) -> list[Event]:
        pass


    @property
    def name(self):
        return self.__class__.__name__