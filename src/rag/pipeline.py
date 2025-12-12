from src.config import Settings
from src.rag.parsers.abstract import Parser
from src.rag.parsers.confluence import ConfluencePageParser
from src.rag.sources.abstract import Source
from src.rag.sources.confluence import ConfluenceSource
from src.rag.steps.load import LoadStep
from src.rag.steps.parse import ParseStep
from src.rag.steps.split import SplitStep
from src.rag.steps.embed import EmbedStep
from src.cruds.embedding import embedding_crud
from src.depedencies import vector_store
from langchain_text_splitters import MarkdownHeaderTextSplitter


class RagPipeline:
    """
    Orchestrates the entire RAG pipeline from loading to embedding.
    It uses a standard Pipe & Filter design pattern.

    Steps :
        load -> parse -> split -> embed.
    """

    def __init__(
        self,
        settings: Settings,
        splitter: MarkdownHeaderTextSplitter,
        source: Source,
        parser: Parser,
    ):
        self.settings = settings
        self.splitter = splitter
        self.source = source
        self.parser = parser

    def run(self):
        """
        Execute the full RAG pipeline using the configured source.
        """
        print("Starting RAG pipeline...")

        # 1. Configure and create the pipeline steps
        load_step = LoadStep(source=self.source)
        parse_step = ParseStep(parser=self.parser)
        split_step = SplitStep(splitter=self.splitter)
        embed_step = EmbedStep(vector_store=vector_store, embedding_crud=embedding_crud)

        # 2. Execute the pipeline by chaining the steps
        raw_pages = load_step.run()
        processed_docs = parse_step.run(raw_pages)
        doc_splits = split_step.run(processed_docs)
        embed_step.run(doc_splits)

        print("RAG pipeline finished successfully.")


if __name__ == "__main__":
    # This demonstrates how to run the pipeline
    # You would typically call this from a CLI command or a scheduled job
    app_settings = Settings()

    # 1. Configure the splitter
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
        ],
        strip_headers=False
    )

    # 2. Configure the source
    source = ConfluenceSource(
        settings=app_settings,
        space_key=app_settings.CONFLUENCE_SPACE_KEY,
        page_title="Slack requests cookbook",
    )

    # 3. Configure the parser
    parser = ConfluencePageParser()

    # 4. Inject dependencies into the pipeline
    pipeline = RagPipeline(
        settings=app_settings, splitter=splitter, source=source, parser=parser
    )

    # 5. Run the pipeline
    pipeline.run()
