from typing import Literal
from uuid import UUID

from src.schemas.events.base import Event
from pydantic import BaseModel

class OfferRankSnapshot(BaseModel):
    db_state: dict
    api_state: dict
    mongo_state: dict

class OfferRankSnapshotRequestedEvent(Event):
    event_type: Literal["offer_rank_snapshot_requested"] = "offer_rank_snapshot_requested"
    product_id: UUID


class OfferRankSnapshotReceivedEvent(Event):
    event_type: Literal["offer_rank_snapshot_received"] = "offer_rank_snapshot_received"
    snapshot: OfferRankSnapshot




# Diagnosis (core outcome)
class OfferRankDiagnosisProposedEvent(Event):
    event_type: Literal["offer_rank_diagnosis_proposed"] = "offer_rank_diagnosis_proposed"

    root_cause: str
    is_expected_behavior: bool
    reasoning: str
    suggested_next_step: str | None


class MessageAddedEvent(Event):
    event_type: Literal["message_added"] = "message_added"

    role: Literal["assistant"]
    content: str