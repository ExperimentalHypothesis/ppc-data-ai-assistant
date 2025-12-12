import logging
from pathlib import Path

import typer

from src.config import settings
from src.embeddings import ConfluenceEmbedding
from src.interfaces.web import run as run_web
from src.interfaces.cli import run as run_cli
from src.interfaces.slack import run as run_slack
from alembic.config import Config as AlembicConfig
from alembic import command as alembic_command

logger = logging.getLogger(__name__)
app = typer.Typer()


def get_alembic_config() -> AlembicConfig:
    config_path = Path(__name__).absolute().parent / "alembic.ini"
    return AlembicConfig(str(config_path))


def init():
    ConfluenceEmbedding(settings).load_to_db()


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
    app()
