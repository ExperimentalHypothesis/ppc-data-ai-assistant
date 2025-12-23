# src/rag/steps/base_step.py
from abc import ABC, abstractmethod
from typing import Any


class Step(ABC):
    """
    Abstract base class for a step in the RAG pipeline.
    """

    @abstractmethod
    def run(self, data: Any) -> Any:
        """
        Execute the step.

        Args:
            data: The input data for the step.

        Returns:
            The processed data.
        """
        pass

    def __call__(self, data: Any) -> Any:
        # Allows chaining steps like: step2(step1(data))
        return self.run(data)
