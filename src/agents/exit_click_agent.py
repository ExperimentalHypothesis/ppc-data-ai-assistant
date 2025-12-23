from src.agents.base import Agent
from src.runtime.state import GlobalState



class ExitClickAgent(Agent):
    def step(self, state: GlobalState) -> dict:
        if state["domain"] != "exit_click":
            return {}

        return {"messages": [{"role": "assistant", "content": "Handling exit intent"}]}
