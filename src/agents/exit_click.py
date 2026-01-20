from src.agents.base import Agent
from src.config import Settings
from src.runtime.state import GlobalState
from src.schemas.events.base import Event
from instructor import Instructor, AsyncInstructor



class ExitClickAgent(Agent):
    def __init__(
        self,
        client: Instructor | AsyncInstructor,
        prompt: str = "...",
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
        if state["domain"] != "exit_click":
            return []

        return []