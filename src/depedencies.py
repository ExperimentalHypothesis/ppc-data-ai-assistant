import instructor
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from openai import OpenAI
from atlassian.confluence import Confluence


from src.config import settings

llm_client  = instructor.from_openai(OpenAI(api_key=settings.OPENAI_API_KEY))


vector_store = PGVector(
    collection_name=settings.DB_COLLECTION,
    embeddings=OpenAIEmbeddings(
        model=settings.LLM_EMBEDDING_MODEL, api_key=settings.OPENAI_API_KEY
    ),
    connection=settings.postgresql,
)
