from sqlalchemy import create_engine, text

from src.adapters.pg_vector import pg_vector
from src.config import settings
from langchain_postgres import PGVector


class EmbedStore:
    def __init__(self, vector_store: PGVector):
        self.engine = create_engine(settings.postgresql)
        self.vector_store = vector_store

    def is_initialized(self) -> bool:
        query = text(
            """
            SELECT COUNT(*) FROM langchain_pg_embedding
            """
        )
        with self.engine.connect() as conn:
            res = conn.execute(query).scalar_one_or_none()
        if res == 0:
            return False
        return True

    def add_documents(self, documents):
        self.vector_store.add_documents(documents)

    def search(self, query: str, top_k: int = 5):
        """
        Semantic knowledge retrieval.
        """
        return self.vector_store.similarity_search(query, k=top_k)



embed_store = EmbedStore(pg_vector)
