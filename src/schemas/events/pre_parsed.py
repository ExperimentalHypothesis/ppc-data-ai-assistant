from typing import Literal
from uuid import UUID

from src.schemas.events.base import Event


class PreParsedEvent(Event):
    """
    Immutable fact:
    These data are logged.
    """
    event_type: Literal["input_pre_parsed"] = "input_pre_parsed"

    product_id: UUID | None = None
    shop_id: UUID | None = None