from typing import List
from langchain.docstore.document import Document
from langchain.vectorstores.base import VectorStore
from src.rag.steps.abstract import Step
from src.cruds.embedding import EmbeddingCRUD

class EmbedStep(Step):
    """
    Pipeline step to embed documents and store them in a vector store.
    """
    def __init__(self, vector_store: VectorStore, embedding_crud: EmbeddingCRUD):
        self.vector_store = vector_store
        self.embedding_crud = embedding_crud

    def run(self, documents: List[Document]) -> None:
        """Embed and store the documents."""
        print("Executing Embed Step...")

        if self.embedding_crud.is_initialized():
            print("Embeddings already exist. Skipping embedding.")
            # Or, you could implement logic to update existing embeddings
            return

        if not documents:
            print("No documents to embed.")
            return

        print(f"Adding {len(documents)} document chunks to the vector store.")
        self.vector_store.add_documents(documents)
        print("Embedding complete.")
