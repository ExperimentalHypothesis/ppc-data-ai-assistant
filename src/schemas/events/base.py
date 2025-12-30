from pydantic import BaseModel, Field
from datetime import datetime
import uuid
from typing import Literal, Dict, Any, List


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
# class ToolCallRequestedEvent(Event):
#     event_type: Literal["tool_call_requested"] = "tool_call_requested"
#
#     tool_name: str
#     arguments: dict
#
#
# class ToolCallCompletedEvent(Event):
#     event_type: Literal["tool_call_completed"] = "tool_call_completed"
#
#     tool_name: str
#     result: dict | str
#
#
# class ToolCallFailedEvent(Event):
#     event_type: Literal["tool_call_failed"] = "tool_call_failed"
#
#     tool_name: str
#     error: str


class RagDocument(BaseModel):
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RagQueryRequestedEvent(Event):
    event_type: Literal["rag_query_requested"] = "rag_query_requested"

    query: str = Field(description="Search query for internal knowledge base")
    top_k: int = Field(default=5, description="Number of documents to retrieve")


class RagResultReceivedEvent(Event):
    event_type: Literal["rag_result_received"] = "rag_result_received"

    documents: List[RagDocument] = Field(
        description="Retrieved documents with content + metadata"
    )
