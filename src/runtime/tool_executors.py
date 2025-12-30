from typing import Any, Dict, List
from src.runtime.tools import ToolExecutor
from src.schemas.events.base import RagDocument, RagResultReceivedEvent
from src.schemas.events.offer_rank import OfferRankSnapshotReceivedEvent, OfferRankSnapshot


def get_db_state(product_id):
    return {product_id: f"db called with {product_id}"}


def get_api_state(product_id):
    return {product_id: f"api called with {product_id}"}


def get_mongo_state(product_id):
    return {product_id: f"mongo called with {product_id}"}


class OfferRankSnapshotExecutor(ToolExecutor):
    def can_handle(self, event) -> bool:
        return event.event_type == "offer_rank_snapshot_requested"
    
    def execute(self, event, context: Dict[str, Any]) -> List:
        snapshot = OfferRankSnapshot(
            db_state=get_db_state(event.product_id),
            api_state=get_api_state(event.product_id),
            mongo_state=get_mongo_state(event.product_id),
        )
        return [OfferRankSnapshotReceivedEvent(snapshot=snapshot)]


class RagQueryExecutor(ToolExecutor):
    def can_handle(self, event) -> bool:
        return event.event_type == "rag_query_requested"
    
    def execute(self, event, context: Dict[str, Any]) -> List:
        embed_store = context['embed_store']
        docs = embed_store.search(
            query=event.query,
            top_k=event.top_k,
        )
        
        return [RagResultReceivedEvent(
            documents=[
                RagDocument(
                    content=doc.page_content,
                    metadata=doc.metadata,
                ) for doc in docs
            ]
        )]