from typing import TypedDict, Literal


class GlobalState(TypedDict, total=False):
    request: str
    classification: dict # TODO pydantic
    domain: Literal["payment", "exit_click", "offer_ranking", "unknown"] # TODO pydantic
    messages: list[dict]
