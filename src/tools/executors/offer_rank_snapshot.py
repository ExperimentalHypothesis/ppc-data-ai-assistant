from sqlalchemy.engine import Engine

from src.schemas.events.base import Event
from src.schemas.events.offer_rank import OfferRankSnapshot, OfferRankSnapshotReceivedEvent
from src.tools.executors.abstract import ToolExecutor
from src.tools.operations.offer_rank.api import get_api_state
from src.tools.operations.offer_rank.db import get_db_state
from src.tools.operations.offer_rank.mongo import get_mongo_state


class OfferRankSnapshotToolExecutor(ToolExecutor):
    event_type = "offer_rank_snapshot_requested"

    def __init__(self, oor_engine: Engine):
        """
        Initialize executor with OOR database engine.
        """
        self.oor_engine = oor_engine

    def execute(self, event: Event) -> list[Event]:
        product_id = event.product_id

        snapshot = OfferRankSnapshot(
            db_state=get_db_state(self.oor_engine, product_id),
            api_state=get_api_state(product_id),
            mongo_state=get_mongo_state(product_id),
        )

        return [
            OfferRankSnapshotReceivedEvent(snapshot=snapshot)
        ]
