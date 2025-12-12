# src/rag/steps/parser.py
from typing import List, Dict, Any

from src.rag.parsers.abstract import Parser, ParsedDocument
from src.rag.steps.abstract import Step


class ParseStep(Step):
    """
    Pipeline step to parse raw data into structured documents.
    """

    def __init__(self, parser: Parser):
        self.parser = parser

    def run(self, raw_pages: List[Dict[str, Any]]) -> List[ParsedDocument]:
        """Process raw pages into clean documents."""
        print("Executing Parse Step...")
        return self.parser.parse(raw_pages)
