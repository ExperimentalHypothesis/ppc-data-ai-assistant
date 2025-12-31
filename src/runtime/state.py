from uuid import UUID
from typing import TypedDict, Literal, NotRequired

from src.schemas.events.offer_rank import OfferRankSnapshot


class GlobalState(TypedDict, total=False):
    """
    State is derived. Events are primary.

    State is:
        •	a projection
        •	a cache
        •	a materialized view

    Events are:
        •	immutable
        •	authoritative
        •	replayable
	"""

    user_request: str
    user_name: str
    user_interface: str

    next_agent: str
    payment_plan: NotRequired[dict]

    rag_documents: list[dict] #



    classification: dict
    domain: Literal["payment", "exit_click", "offer_ranking", "unknown"]
    messages: list[dict]

    # offer rank specific
    offer_rank_diagnosis: list[str]
    offer_rank_snapshot: OfferRankSnapshot
    product_id: UUID # who will pass it here? Classifier or pre-parser agent
