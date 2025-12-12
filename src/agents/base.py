from abc import ABC, abstractmethod
from instructor import Instructor, AsyncInstructor

from src.config import Settings


class Agent(ABC):
    def __init__(self,
                 client: Instructor | AsyncInstructor,
                 settings: Settings | None = None):
        self.client = client
        self.settings = settings or Settings()


    @abstractmethod
    def solve(self, request: str): # todo add some type of response model
        pass
