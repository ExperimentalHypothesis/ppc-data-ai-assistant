from abc import ABC, abstractmethod
from typing import List, Any, TypeVar

RawDocument = TypeVar("RawDocument")
ParsedDocument = TypeVar("ParsedDocument")


class Parser(ABC):
    """Abstract base class for a parser in the RAG pipeline."""

    @abstractmethod
    def parse(self, raw_data: List[RawDocument]) -> List[ParsedDocument]:
        """
        Parses a list of raw data inputs into a list of structured data outputs.

        Args:
            raw_data: A list of raw data items (e.g., from a source).

        Returns:
            A list of parsed data items.
        """
        raise NotImplementedError
