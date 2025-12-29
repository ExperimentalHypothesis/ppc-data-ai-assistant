from typing import List
from langchain.docstore.document import Document
from langchain.vectorstores.base import VectorStore

from src.persistence.embed_store import EmbedStore
from src.rag.steps.abstract import Step


class EmbedStep(Step):
    """
    Pipeline step to embed documents and store them in a vector store.
    """
    def __init__(self, embed_store: EmbedStore):
        self.embed_store = embed_store

    def run(self, documents: List[Document]) -> None:
        """Embed and store the documents."""
        print("Executing Embed Step...")

        if self.embed_store.is_initialized():
            print("Embeddings already exist. Skipping embedding.")
            return

        if not documents:
            print("No documents to embed.")
            return

        print(f"Adding {len(documents)} document chunks to the vector store.")
        self.embed_store.add_documents(documents)
        print("Embedding complete.")
