# src/rag/sources/base_source.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any


class Source(ABC):
    """
    Abstract base class for all data sources.
    """

    @abstractmethod
    def load(self) -> List[Dict[str, Any]]:
        """
        Load data from the source and return a list of raw documents.
        In the case of Confluence, these are page objects.
        """
        pass
