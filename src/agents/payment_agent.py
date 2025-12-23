from src.agents.base import Agent
from src.state.state import GlobalState


class PaymentAgent(Agent):
    def step(self, state: GlobalState) -> dict:
        if state["active_domain"] != "payment":
            return {}

        # business logic / LLM / tools
        return {
            "messages": [
                {"role": "assistant", "content": "Handling payment issue"}
            ]
        }

