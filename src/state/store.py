import json
from abc import ABC, abstractmethod
from datetime import datetime

from sqlalchemy.orm import Session


class AbstractStore(ABC):
    """
    Defines the interface for a store that persists the state and transitions of the engine.
    """

    @abstractmethod
    def save_initial_state(self, run_id: str, state: dict):
        """Saves the initial state of a new run."""
        pass

    @abstractmethod
    def save_transition(self, run_id: str, agent_name: str, delta: dict, resulting_state: dict):
        """Saves a single transition (an agent's delta and the resulting state)."""
        pass


class PostgresStore(AbstractStore):
    def __init__(self, db: Session):
        self.db = db

    def save_initial_state(self, run_id: str, state: dict):
        # TODO: Implement database logic to save the initial state
        print(f"[{run_id}] Saving initial state...")
        pass

    def save_transition(self, run_id: str, agent_name: str, delta: dict, resulting_state: dict):
        # TODO: Implement database logic to save the transition
        print(f"[{run_id}] Saving transition for agent '{agent_name}'...")
        pass



## -- -

class InMemoryStore: # TODOO move to deps as singleton
    def __init__(self):
        self.states = []
        self.transitions = []

    def save_state(self, state):
        self.states.append(state)

    def save_transition(self, agent_name, delta, state):
        self.transitions.append({
            "agent": agent_name,
            "delta": delta,
            "resulting_state": state,
        })


class FileStore:
    def __init__(self, path="run.log"):
        self.path = path

    def save_state(self, state):
        with open(self.path, "a") as f:
            f.write(json.dumps({
                "type": "state",
                "timestamp": datetime.utcnow().isoformat(),
                "state": state
            }) + "\n")

    def save_transition(self, agent_name, delta, state):
        with open(self.path, "a") as f:
            f.write(json.dumps({
                "type": "delta",
                "agent": agent_name,
                "timestamp": datetime.utcnow().isoformat(),
                "delta": delta
            }) + "\n")
