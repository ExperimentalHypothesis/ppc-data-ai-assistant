from typing import List, Dict, Any

from src.rag.sources.abstract import Source


class SlackSource(Source):

    def load(self) -> List[Dict[str, Any]]:
        pass
