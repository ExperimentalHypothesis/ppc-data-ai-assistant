from typing import Literal, List, Dict, Any
from pydantic import Field
from src.schemas.events.base import Event
from pydantic import BaseModel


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