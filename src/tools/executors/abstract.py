from abc import ABC, abstractmethod
from typing import List

from src.schemas.events.base import Event


class ToolExecutor(ABC):
    """
    Executes side effects declared by agents.

    Contract:
    - Input: RequestedEvent
    - Output: list[Event] (usually 1 ReceivedEvent)
    """

    event_type: str  # must be set by subclass

    @abstractmethod
    def execute(self, event: Event) -> List[Event]:
        raise NotImplementedError
