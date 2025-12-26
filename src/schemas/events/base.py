from pydantic import BaseModel
from datetime import datetime
import uuid
from typing import Literal


class Event(BaseModel):
    """
    A single immutable fact that happened at a specific time.
    """
    event_id: uuid.UUID = uuid.uuid4()
    event_type: str
    created_at: datetime = datetime.utcnow()

    class Config:
        frozen = True  # immutable


class NextAgentSelectedEvent(Event):
    event_type: Literal["next_agent_selected"] = "next_agent_selected"
    next_agent: str


class MessageAddedEvent(Event):
    event_type: Literal["message_added"] = "message_added"
    role: Literal["system", "assistant", "user"]
    content: str
