from typing import Literal

from src.schemas.events.base import Event


class OffersRankedEvent(Event):
    event_type: Literal["offers_ranked"] = "offers_ranked"

    ranked_offers: list[dict]
    reasoning: str