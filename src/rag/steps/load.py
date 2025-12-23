# src/rag/steps/load.py
from typing import List, Dict, Any
from src.rag.steps.abstract import Step
from src.rag.sources.abstract import Source


class LoadStep(Step):
    """
    Pipeline step to load raw data from a source.
    """

    def __init__(self, source: Source):
        self.source = source

    def run(self) -> List[Dict[str, Any]]:
        """Load data from the configured source."""
        print("Executing Load Step...")
        return self.source.load()
