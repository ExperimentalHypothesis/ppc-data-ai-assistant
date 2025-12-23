from src.config import settings
from langchain_postgres import PGVector
from langchain_openai import OpenAIEmbeddings

vector_store = PGVector(
    collection_name=settings.DB_COLLECTION,
    embeddings=OpenAIEmbeddings(
        model=settings.LLM_EMBEDDING_MODEL,
        api_key=settings.OPENAI_API_KEY
    ),
    connection=settings.postgresql,
)
