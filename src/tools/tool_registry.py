from src.tools.executors.abstract import ToolExecutor
from src.tools.executors.offer_rank_snapshot import OfferRankSnapshotToolExecutor
from src.tools.executors.rag_query import RagQueryToolExecutor


class ToolRegistry:
    """
    Register tools dynamically. This is a global singleton object.
    """
    def __init__(self):
        self._executors = {}

    def set(self, executor: ToolExecutor):
        self._executors[executor.event_type] = executor

    def get(self, event_type: str) -> ToolExecutor | None:
        return self._executors.get(event_type)

