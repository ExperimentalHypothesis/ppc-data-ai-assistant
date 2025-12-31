# from src.runtime.tools import get_mongo_state, get_api_state, get_db_state
from src.schemas.events.base import Event, RagResultReceivedEvent, RagDocument
from src.tools.executors.abstract import ToolExecutor


class RagQueryToolExecutor(ToolExecutor):
    event_type = "rag_query_requested"

    def __init__(self, embed_store):
        self.embed_store = embed_store

    def execute(self, event) -> list[Event]:
        docs = self.embed_store.search(
            query=event.query,
            top_k=event.top_k,
        )

        return [
            RagResultReceivedEvent(
                documents=[
                    RagDocument(
                        content=doc.page_content,
                        metadata=doc.metadata,
                    )
                    for doc in docs
                ]
            )
        ]