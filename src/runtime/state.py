from typing import TypedDict, Literal


class GlobalState(TypedDict, total=False):
    request: str
    classification: dict
    domain: Literal["payment", "exit_click", "offer_ranking", "unknown"]
    messages: list[dict]
