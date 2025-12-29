from typing import TypedDict, Literal, NotRequired, assert_type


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
    payment_plan: NotRequired[dict]

    rag_documents: list[dict]

    request: str
    classification: dict # TODO pydantic
    domain: Literal["payment", "exit_click", "offer_ranking", "unknown"] # TODO pydantic
    messages: list[dict]

