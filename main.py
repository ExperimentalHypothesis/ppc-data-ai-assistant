import logging
from pathlib import Path

import typer
from langchain_text_splitters import MarkdownHeaderTextSplitter

from src.config import settings, Settings
from src.interfaces.web import run as run_web
from src.interfaces.cli import run as run_cli
from src.interfaces.slack import run as run_slack
from alembic.config import Config as AlembicConfig
from alembic import command as alembic_command
from src.rag.parsers.confluence import ConfluencePageParser
from src.rag.pipeline import RagPipeline
from src.rag.sources.confluence import ConfluenceSource

logger = logging.getLogger(__name__)
app = typer.Typer()

def run_confluence_pipeline(confluence_page: str):
    app_settings = Settings()
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
        ],
        strip_headers=False
    )
    source = ConfluenceSource(
        settings=app_settings,
        space_key=app_settings.CONFLUENCE_SPACE_KEY,
        page_title=confluence_page,
    )
    parser = ConfluencePageParser()
    pipeline = RagPipeline(
        settings=app_settings, splitter=splitter, source=source, parser=parser
    )
    pipeline.run()


def get_alembic_config() -> AlembicConfig:
    config_path = Path(__name__).absolute().parent / "alembic.ini"
    return AlembicConfig(str(config_path))

def init():
    page = "Slack requests cookbook"
    # run_confluence_pipeline(page)


@app.command()
def upgrade_db(revision: str = "head"):
    alembic_command.upgrade(get_alembic_config(), revision)
    logger.info("Migration to %s done", revision)


@app.command()
def web():
    """
    Run the web client for the chatbot
    """
    init()
    run_web()


@app.command()
def cli():
    """
    Run the cli client for the chatbot
    """
    init()
    run_cli()


@app.command()
def slack():
    """
    Run the slack client for the chatbot
    """
    init()
    run_slack()


if __name__ == "__main__":
    print("Ada")
    app()
