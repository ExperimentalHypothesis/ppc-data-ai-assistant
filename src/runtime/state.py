from typing import TypedDict, Literal, NotRequired


class GlobalState(TypedDict, total=False):
    payment_plan: NotRequired[dict]

    rag_documents: list[dict]

    request: str
    classification: dict # TODO pydantic
    domain: Literal["payment", "exit_click", "offer_ranking", "unknown"] # TODO pydantic
    messages: list[dict]
