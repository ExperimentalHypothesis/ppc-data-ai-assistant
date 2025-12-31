from uuid import UUID
from typing import TypedDict, Literal, NotRequired

from src.schemas.events.offer_rank import OfferRankSnapshot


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
    total=False
):
    """
    A thing belongs in GlobalState if and only if,
    it is a fact that future decisions depend on

    For every candidate field:

    1. Is it produced by an Event?
    If not → ❌ not state
    (State is derived, never authored)

    2. Will some agent make a different decision if this changes?
    If yes → ✅ state
    If no → ❌ probably logging / message only

    3. Is it stable after it appears?
    If it mutates → ❌ smells wrong
    (State accumulates facts, doesn’t mutate meaning)

    4. Would replaying events need this to reproduce behavior?
    If yes → ✅ must be in state
    If no → ❌ can be omitted

    5. Is it part of the system’s “official memory”?
    If yes → ✅ state
    If it’s “ephemeral reasoning” → ❌ event-only or prompt-only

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


