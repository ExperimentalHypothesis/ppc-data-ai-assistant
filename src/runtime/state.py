from uuid import UUID
from typing import TypedDict, Literal, NotRequired

from src.schemas.events.offer_rank import OfferRankSnapshot


class PreParsedStateMixin(TypedDict, total=False):
    """
    Obvious structured data (UUIDs, dates, etc.) extracted from user input.
    Domain-agnostic.
    """
    product_id: UUID
    shop_id: UUID

class UIStateMixin(TypedDict, total=False):
    """ ui specific state"""
    user_request: str
    user_name: str
    user_interface: str


class ClassificationStateMixin(TypedDict, total=False):
    """ classification specific state """
    classification: dict
    domain: Literal["payment", "exit_click", "offer_ranking", "unknown"]
    next_agent: str


class OfferRankStateMixin(TypedDict, total=False):
    """ oor specific state """
    offer_rank_diagnosis: list[str]
    offer_rank_snapshot: OfferRankSnapshot
    product_id: UUID


class PaymentStateMixin(TypedDict, total=False):
    """ payment specific state"""
    payment_plan: NotRequired[dict]


class GlobalState(
    UIStateMixin,
    ClassificationStateMixin,
    OfferRankStateMixin,
    PaymentStateMixin,
    PreParsedStateMixin,
    total=False
):
    """
    A thing belongs in GlobalState if and only if,
    it is a fact that future decisions depend on

    Global, derived, replayable state.
    Projection of all known facts.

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

    rag_documents: list[dict]


