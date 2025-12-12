# PPC AI Chatbot

Chatbot prototype designed to answer question on given documentation. It utilizes a Retrieval-Augmented Generation (RAG) pipeline to provide accurate, context-aware answers from loaded document.

The flow of the data and data storage access in LLM apps might be complex. For that reason, the interaction with DB will be in this case handled via only 2 services: 1 for reading, 1 for writing.

![img.png](img.png)
## Developing principles
AI agent applications can be hard to debug. This is why we need to ensure that this application can be easily 'debugable' using the Pycharm debugger.

## Project structure (simple chatbot)
Follow this project structure when implementing new things.

### Interfaces
Used for interacting with actor/users. Can be slack/CLI/web and so on.

### CRUD

Operations interacting with the database. 

### Services

Contains business logic functionality.

### Agents
Each agent has its own file/packages (depending on the complexity) in the `agents` package. Each agent corresponds to 1 class. Agents have their dependencies injected during creation so they are not need for every call.

### Schemas
Every schema is stored in the `schemas` packages.

### Tools
Each tool has its own file/packages (depending on the complexity) in the `tools` package. Each tool corresponds to 1 class.


## Getting Started

Follow these instructions to set up and run the chatbot on your local machine.

### Prerequisites

- Python 3.13 or higher
- UV as package manager
- An OpenAI API key
- Docker

### Installation

```
git clone 
uv sync
```

### Configuration

1.  **Create a `.env` file** in the root directory of the project from the exampled `.env.example` file.

2. **Run postgresql database**
```bash
make up-d
uv run alembic upgrade head
make slack
```

## Setting up Slack App

1. Create a new Slack App in your workspace.
2. Go to "OAuth & Permissions" and add the following bot token scopes:
    * `users:read`
    * `chat:write`
    * `channels:history`
    * `channels:read`
    * `goups:history`
    * `groups:read`
3. Install the app to your workspace.
4. Copy the "Bot User OAuth Token" from OAuth & Permission to .env
5. Go to "Socket Mode" and copy the "App-Level token" to .env
5. Go back Slack App settings, find Event Subscription add:
    * `message.channels`
    * `message.groups`
    * `message.im`


## Invite the app into Slack channel

Go to a channel and write `/invite @AppName`. 
Slack should register the app, and every request will be sent to the python hook


## TODO
- expand rest_api tool see class docstring
- agent loop
- helm chart and deployment + deploy/build pipelines
- implement cli interface for local development
