from abc import ABC, abstractmethod
from instructor import Instructor, AsyncInstructor

from src.config import Settings
from src.state.state import GlobalState


class Agent(ABC):
    def __init__(self,
                 client: Instructor | AsyncInstructor,
                 settings: Settings | None = None):
        self.client = client
        self.settings = settings or Settings()


    def step(self, state: GlobalState) -> dict:
        raise NotImplementedError
