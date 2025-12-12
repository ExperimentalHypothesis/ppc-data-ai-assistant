# Gemini Project: AI On-call Assistant

This document provides a comprehensive overview of the AI On-call Assistant project, designed to be used as a context for interacting with the Gemini AI.

## Project Overview

The project is a Python-based AI chatbot designed to answer questions based on provided documentation. It utilizes a Retrieval-Augmented Generation (RAG) pipeline to provide accurate, context-aware answers. The application is built with a modular architecture, separating concerns into interfaces, CRUD operations, services, agents, and tools.

**Key Technologies:**

*   **Backend:** Python, FastAPI (implied by `uvicorn` and `web` interface)
*   **AI/ML:** LangChain, OpenAI, Faiss
*   **Database:** PostgreSQL with pgvector for embeddings
*   **CLI:** Typer
*   **Dependencies:** Managed with `uv` and defined in `pyproject.toml`
*   **Containerization:** Docker, Docker Compose
*   **Deployment:** Helm

## Building and Running

The project uses a `Makefile` to simplify common tasks.

*   **Install dependencies:**
    ```bash
    uv sync
    ```

*   **Run the database:**
    ```bash
    make up-d
    ```

*   **Run database migrations:**
    ```bash
    uv run alembic upgrade head
    ```

*   **Run the application:**
    The application has three interfaces: a web interface, a command-line interface (CLI), and a Slack interface.

    *   **Web:**
        ```bash
        make web
        ```
    *   **CLI:**
        ```bash
        make cli
        ```
    *   **Slack:**
        ```bash
        make slack
        ```

## Development Conventions

*   **Linting and Formatting:** The project uses `ruff` for linting and formatting.
    *   `make ruff-lint`
    *   `make ruff-format`
*   **Type Checking:** `mypy` is used for static type checking.
    *   `make mypy`
*   **Pre-commit Hooks:** The project uses `pre-commit` to enforce code quality.
    *   `make lint`
*   **Project Structure:**
    *   **`src/interfaces`**: For interacting with users (CLI, web, Slack).
    *   **`src/cruds`**: For database operations.
    *   **`src/services`**: For business logic.
    *   **`src/agents`**: For AI agent implementations.
    *   **`src/tools`**: For tools that agents can use.
    *   **`src/schemas`**: For Pydantic schemas.
    *   **`src/database`**: For database tables.
    *   **`src/config.py`**: For application configuration.
    *   **`main.py`**: The entry point for the application.
    *   **`pyproject.toml`**: Defines project dependencies.
    *   **`Makefile`**: Contains useful commands.
    *   **`alembic/`**: Contains database migration scripts.
    *   **`docker-compose.yaml`**: Defines the services for local development.
    *   **`chart/`**: Contains the Helm chart for deployment.
