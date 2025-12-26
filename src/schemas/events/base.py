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


class PromptUsedEvent(Event):
    event_type: Literal["prompt_used"] = "prompt_used"

    agent_name: str
    prompt_name: str
    prompt_version: str | None = None
    prompt_message: str
    model: str


class NextAgentSelectedEvent(Event):
    event_type: Literal["next_agent_selected"] = "next_agent_selected"
    next_agent: str


class MessageAddedEvent(Event):
    event_type: Literal["message_added"] = "message_added"
    role: Literal["system", "assistant", "user"]
    content: str


# tools
class ToolCallRequestedEvent(Event):
    event_type: Literal["tool_call_requested"] = "tool_call_requested"

    tool_name: str
    arguments: dict


class ToolCallCompletedEvent(Event):
    event_type: Literal["tool_call_completed"] = "tool_call_completed"

    tool_name: str
    result: dict | str


class ToolCallFailedEvent(Event):
    event_type: Literal["tool_call_failed"] = "tool_call_failed"

    tool_name: str
    error: str
