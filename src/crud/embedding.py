from sqlalchemy import create_engine, text

from src.config import settings


class EmbeddingCRUD:
    def __init__(self):
        self.engine = create_engine(settings.postgresql)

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


embedding_crud = EmbeddingCRUD()
