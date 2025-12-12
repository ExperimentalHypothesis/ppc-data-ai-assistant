# src/rag/steps/split.py
from typing import List
from langchain.docstore.document import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter

from src.rag.parsers.confluence import ParsedConfluencePage
from src.rag.steps.abstract import Step

class SplitStep(Step):
    """
    Pipeline step to split documents into smaller chunks.
    """
    def __init__(self, splitter: MarkdownHeaderTextSplitter):
        self.splitter = splitter

    def run(self, pages: List[ParsedConfluencePage]) -> List[Document]:
        """Split pages into smaller chunks."""

        print("Executing Split Step...")
        all_splits = []
        for page in pages:
            base_metadata = {
                "title": page.title,
                "page_id": page.page_id,
                "url": page.url,
                "version": page.version,
                "service": page.service,
            }
            splits = self.splitter.split_text(page.markdown)
            
            for split in splits:
                split.metadata.update(base_metadata)

            all_splits.extend(splits)
        
        print(f"Split {len(pages)} pages into {len(all_splits)} chunks.")
        return all_splits
