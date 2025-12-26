from src.agents.base import Agent
from src.runtime.state import GlobalState
from src.schemas.events.base import Event


class PaymentAgent(Agent):
    def step(self, state: GlobalState) -> list[Event]:
        if state["domain"] != "payment":
            return []

        # business logic / LLM / tools
        return [ ]
