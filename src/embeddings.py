import logging

from langchain_community.document_loaders import ConfluenceLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy import create_engine

from src.config import Settings
from src.cruds.embedding import EmbeddingCRUD
from src.depedencies import vector_store


class ConfluenceEmbedding:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.logger = logging.getLogger(__name__)
        self.crud = EmbeddingCRUD()

        self.engine = create_engine(self.settings.postgresql)

    def load_to_db(self):
        self.logger.info("Loading embeddings into db")
        if not self.crud.is_initialized():
            self.logger.info("Creating embeddings")
            text_splitter = self._init_text_splitter()

            documents = self._load_confluence()
            text_splitter.split_documents(documents)
            if not documents:
                self.logger.error("No documents found to embed.")
                return
            vector_store.add_documents(documents)
        else:
            self.logger.info("Embeddings already exist, skipping")

    def _load_confluence(self):
        """Loads all documents from a specified Confluence space."""
        self.logger.info(
            f"Loading documents from Confluence space: {self.settings.CONFLUENCE_SPACE_KEY}"
        )
        try:
            loader = ConfluenceLoader(
                url=self.settings.CONFLUENCE_URL,
                username=self.settings.CONFLUENCE_USER_EMAIL,
                api_key=self.settings.CONFLUENCE_API_TOKEN,
                space_key=self.settings.CONFLUENCE_SPACE_KEY,
            )
            documents = loader.load()
            self.logger.info(
                f"Successfully loaded {len(documents)} documents from Confluence."
            )
            return documents
        except Exception as e:
            self.logger.error(f"Failed to load documents from Confluence: {e}")
            return []

    def _init_text_splitter(self):
        self.logger.info("Initializing text splitter..")

        return RecursiveCharacterTextSplitter(
            chunk_size=self.settings.SPLITTER_CHUNK_SIZE,
            chunk_overlap=self.settings.SPLITTER_OVERLAP,
            length_function=len,
        )
