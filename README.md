# PPC On-call Assistant

**An event-sourced, state-centric AI assistant designed for Slack, utilizing RAG and deterministic orchestration.**

This repository implements a robust LLM agent engine where state is derived, not stored. It is designed to be auditable, replayable, and safe for non-deterministic AI behaviors.


---

## 📚 Documentation

This project follows a strict **Event Sourcing** architecture. 
For a deep dive into the system design, state management, and "Law of the Engine," please read:

👉 **[ARCHITECTURE.md](ARCHITECTURE.md)**

---

## ⚡️ Quick Start

### Prerequisites

- **Python 3.13+**
- **Docker** & **Docker Compose**
- **UV** (Python package manager)
- **OpenAI API Key**

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repo-url>
    cd <repo-name>
    ```

2.  **Install dependencies:**
    ```bash
    uv sync
    ```

3.  **Environment Setup:**
    Create a `.env` file in the root directory (use `.env.example` as a reference):
    ```ini
    OPENAI_API_KEY=sk-...
    SLACK_BOT_TOKEN=xoxb-...
    SLACK_APP_TOKEN=xapp-...
    # Add database credentials as needed
    ```

### Running the Infrastructure

1.  **Start Database (PostgreSQL + pgvector):**
    ```bash
    make up-d
    ```

2.  **Initialize Tables:**
    ```bash
    make tables
    ```

3.  **Run the Slack Bot:**
    ```bash
    make slack
    ```

---

## 🤖 Slack Integration

1.  **Create a Slack App** in your workspace settings.
2.  **Scopes:** Add `users:read`, `chat:write`, `channels:history`, `groups:history`.
3.  **Socket Mode:** Enable Socket Mode and copy the `App-Level Token` to your `.env`.
4.  **Event Subscriptions:** Subscribe to `message.channels`, `message.groups`, `message.im`.
5.  **Invite the Bot:** Go to your desired channel and type:
    ```text
    /invite @PPC-Assistant
    ```
