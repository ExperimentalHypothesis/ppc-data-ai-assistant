from src.agents.base import Agent
from src.runtime.state import GlobalState
from src.schemas.events.base import Event


class ExitClickAgent(Agent):
    def step(self, state: GlobalState) -> list[Event]:
        if state["domain"] != "exit_click":
            return []

        return []