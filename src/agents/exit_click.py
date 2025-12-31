from src.agents.base import Agent
from src.runtime.state import GlobalState
from src.schemas.events.base import Event


class ExitClickAgent(Agent):
    def propose(self, state: GlobalState) -> list[Event]:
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