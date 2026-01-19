# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

PPC On-call Assistant is an **event-sourced, state-centric AI assistant** for Slack that uses RAG and deterministic orchestration. The system is designed to be auditable, replayable, and safe for non-deterministic LLM behaviors.

**Core Principle**: State is derived, not stored. Events are authoritative. State is disposable. The authoritative record is the immutable event log, not database rows. If state and event log ever disagree, the event log is always correct.


## Essential Reading

**Before making architectural changes**, read `ARCHITECTURE.md` for the complete design philosophy and system constraints.

## Common Commands

### Development Workflow
```bash
# Install dependencies
uv sync

# Start PostgreSQL + pgvector database
make up-d

# Initialize database tables (run migrations)
make tables

# Run the Slack bot
make slack

# Run the web interface
make web

# Run the CLI
make cli
```

### Code Quality
```bash
# Run ruff linter
make ruff-lint

# Run ruff formatter
make ruff-format

# Run mypy type checker
make mypy

# Run all pre-commit hooks
make lint
```

### Database
```bash
# Enter PostgreSQL prompt
make db

# Enter pgcli (better PostgreSQL CLI)
make pdb
```

## Architecture: Event Sourcing System

This project follows **strict Event Sourcing** - understanding this is critical to working on the codebase.

### Core Components

#### 1. **Engine** (`src/runtime/engine.py`)
The orchestrator and time keeper. Domain-agnostic.

- **Responsibilities**: Controls main event loop, persists events to EventStore, coordinates tool execution, triggers reducer on each event
- **Key Pattern**: Agent proposes events → Engine stores event → Engine applies via Reducer → Engine saves snapshot → Engine checks for tool executor → Execute tool if needed → Loop continues

#### 2. **Reducer** (`src/runtime/reducer.py`)
Pure function that defines state evolution. The "law" of the system.

- **Signature**: `(CurrentState, Event) → NewState`
- **Critical Rules**:
  - NEVER talks to DB or calls services
  - NEVER mutates events, only affects snapshots
  - Must be deterministic & synchronous
  - Uses pattern matching on `event.event_type`

#### 3. **Agents** (`src/agents/`)
Stateless proposers that read state and emit events.

- **Signature**: `Agent(State) → list[Event]`
- **Critical Constraints**:
  - CAN observe state
  - CANNOT mutate state directly
  - CANNOT call tools directly
  - Can ONLY propose events
  - Must be stateless and pure

At any time, exactly one agent is considered active, determined by state["next_agent"].
Agents that are not active must return an empty event list.

Message events represent observable communication facts (what was said),
not reasoning state and not agent memory.

#### 4. **GlobalState** (`src/runtime/state.py`)
TypedDict composition of domain-specific mixins. Single source of truth for agents.

- Composed of: `UIStateMixin`, `ClassificationStateMixin`, `OfferRankStateMixin`, `PaymentStateMixin`
- Contains: message history, classification, slots, system flags, RAG documents

#### 5. **Tool System** (`src/tools/`)
Manages side effects through event-driven pattern.

**Pattern**: Agent detects missing data → Emits `*RequestedEvent` → Engine finds executor in ToolRegistry → Executor runs (side effect) → Emits `*ReceivedEvent` → Reducer updates state → Agent runs again

- **ToolRegistry** (`src/tools/tool_registry.py`): Maps event_type → ToolExecutor
- **Executors** (`src/tools/executors/`):
  - `RagQueryToolExecutor`: Handles `rag_query_requested`
  - `OfferRankSnapshotToolExecutor`: Handles `offer_rank_snapshot_requested`

#### 6. **Persistence** (`src/persistence/`)
Event store and vector store.

**Three Sacred Tables**:
- `runs`: Immutable initial state (written once)
- `state_transitions`: Append-only event log (ordered by run_id, step)
- `state_snapshots`: Disposable cache for performance

**Key Rule**: If you delete all snapshots, the system can reconstruct exact state by replaying the event log.

### Missing Facts & Human-in-the-Loop

If an agent cannot proceed due to missing user-provided information, it must emit a MissingFactDeclaredEvent.
This event:
* •	Does not trigger routing
* •	Does not terminate the run
* •	Causes the interface layer to prompt the user

When the user replies, the new input is parsed and the same agent resumes.


### Execution Flow

```
User sends message (Slack/Web/CLI)
    ↓
Interface creates Run with Initial State
    ↓
Engine starts loop
    ├─ Emits UserRequestReceivedEvent (always first)
    ├─ Reducer applies event → state updated
    └─ Snapshot saved
    ↓
Loop: Agent proposes events
    ├─ For each event:
    │   ├─ Store in event_store
    │   ├─ Apply via reducer (state changes)
    │   ├─ Save snapshot
    │   └─ Check if tool executor exists
    │       └─ If yes: execute tool → emit result events → update state
    └─ Continue until agent returns empty list
    ↓
Return final_state and run_id
    ↓
Interface formats and sends response
```

### Agents

1. **ClassificationAgent** (`src/agents/classification.py`)
   - Routes user requests to appropriate domain
   - Emits: `DomainClassifiedEvent`, `NextAgentSelectedEvent`, `MessageAddedEvent`

2. **OfferRankAgent** (`src/agents/offer_rank.py`)
   - Diagnoses offer ranking issues
   - Requests RAG + snapshot data via events
   - Emits: `OfferRankDiagnosisProposedEvent`

3. **PaymentAgent** (`src/agents/payment.py`)
   - Handles payment/billing issues
   - Requests RAG knowledge
   - Emits: `PaymentPlanProposedEvent`

4. **ExitClickAgent** (`src/agents/exit_click.py`)
   - Handles exit click issues (stub)

## RAG System

### Architecture: Pipes & Filters Pattern

```
Source → LoadStep → ParseStep → SplitStep → EmbedStep → pgvector DB
```

### Components

- **Sources** (`src/rag/sources/`): Load data from Confluence, Slack
- **Parsers** (`src/rag/parsers/`): Parse/clean HTML
- **Steps** (`src/rag/steps/`): Load → Parse → Split → Embed
- **Pipeline** (`src/rag/pipeline.py`): Orchestrates the flow
- **EmbedStore** (`src/persistence/embed_store.py`): Wraps LangChain PGVector

### Configuration (from `.env`)

```
SPLITTER_CHUNK_SIZE=1000
SPLITTER_OVERLAP=100
LLM_EMBEDDING_MODEL=text-embedding-3-small
```

## Key Design Patterns

| Pattern | Usage |
|---------|-------|
| Event Sourcing | Core architecture - immutable event log, derived state |
| Pipes & Filters | RAG ingestion pipeline |
| Strategy Pattern | Tool executors, agents |
| Registry Pattern | ToolRegistry for dynamic tool lookup |
| Mixin Pattern | TypedDict composition for GlobalState |
| Discriminated Union | Events via event_type discriminator |
| Pure Functions | Reducer, agents |
| Dependency Injection | Engine, agents, executors receive dependencies |

## Dependency Rules (Critical)

```
Interfaces (Slack/Web/CLI)
         ↓
Agents ←─── Events
         ↓
Tool Executors
         ↓
Core Runtime (Engine, Reducer, GlobalState) ← Domain Agnostic, Extractable
         ↓
Persistence (EventStore, EmbedStore)
         ↓
Database / External APIs
```

**Rules**:
1. Dependencies flow downward only
2. Lower layers MUST NOT import higher layers
3. Core Runtime is domain-agnostic and should be extractable as a library

## Technology Stack

- **Language**: Python 3.13+
- **LLM**: OpenAI (gpt-4o-mini default, via instructor for structured outputs)
- **Database**: PostgreSQL + pgvector extension
- **ORM**: SQLAlchemy v2
- **RAG**: LangChain, LangChain-OpenAI, LangChain-PostgreSQL
- **Messaging**: Slack Bolt
- **Package Manager**: UV
- **Migrations**: Alembic
- **Code Quality**: Ruff, MyPy, Pre-commit

## Working with Events

### Creating New Events

1. Define event in `src/schemas/events/` (extend `Event` base class)
2. Add `event_type` discriminator field
3. Make it frozen Pydantic model (`model_config = ConfigDict(frozen=True)`)
4. Add case in `src/runtime/reducer.py` to handle state transformation
5. If event requires tool execution, create executor in `src/tools/executors/`
6. Register executor in ToolRegistry (see interface files)

### Event Naming Convention

- **Requested**: Agent needs data (e.g., `RagQueryRequestedEvent`)
- **Received**: Tool result available (e.g., `RagResultReceivedEvent`)
- **Proposed**: Agent's conclusion (e.g., `PaymentPlanProposedEvent`)
- **Added/Selected/Classified**: State change (e.g., `MessageAddedEvent`)

## Working with Agents

### Agent Constraints

- ✅ CAN observe state
- ✅ CAN call LLM (use `instructor` for structured outputs)
- ✅ CAN emit multiple events
- ❌ CANNOT mutate state directly
- ❌ CANNOT call tools directly
- ❌ CANNOT have side effects
- ❌ CANNOT be stateful

### Agent Pattern

```python
class MyAgent(Agent):
    name = "MyAgent"

    def propose(self, state: GlobalState) -> list[Event]:
        # 1. Check if we have required data
        if "required_data" not in state:
            return [DataRequestedEvent(...)]

        # 2. Do computation (LLM call, etc.)
        result = self.llm_client.create(...)

        # 3. Return events representing findings
        return [
            MyResultEvent(result=result),
        ]
```

### Termination

Agent returns empty list `[]` when done. This breaks the engine loop.

## Working with Tools

### Tool Pattern

Agents don't call tools. They declare missing facts via events.

```python
# ❌ WRONG - Agent calling tool directly
def propose(self, state):
    data = self.fetch_from_api()  # Side effect!
    return [ResultEvent(data=data)]

# ✅ CORRECT - Agent requesting via event
def propose(self, state):
    if "api_data" not in state:
        return [ApiDataRequestedEvent(params=...)]

    # Now we have the data in state
    return [ResultEvent(data=state["api_data"])]
```

### Creating New Tool Executor

1. Create executor class in `src/tools/executors/`
2. Extend `ToolExecutor` abstract base
3. Set `event_type` attribute
4. Implement `execute(event) -> list[Event]` method
5. Register in ToolRegistry during initialization

## Common Gotchas

### 1. Reducer Must Be Pure

```python
# ❌ WRONG
def reducer(state, event):
    db.save(event)  # Side effect!
    return state

# ✅ CORRECT
def reducer(state, event):
    new_state = state.copy()
    new_state["field"] = event.value
    return new_state
```

### 2. State Changes Only Through Reducer

```python
# ❌ WRONG
def propose(self, state):
    state["messages"].append(msg)  # Direct mutation!
    return []

# ✅ CORRECT
def propose(self, state):
    return [MessageAddedEvent(role="assistant", content=msg)]
```

### 3. Tool Registry Returns None for Unknown Events

The `ToolRegistry.get(event_type)` method returns `None` for unregistered event types (not all events have tools). The engine checks this:

```python
executor = self.tool_registry.get(event.event_type)
if executor:
    tool_events = executor.execute(event)
```

### 4. Gradio Interface Expects String

The web interface (`src/interfaces/web.py`) must extract the assistant's message from final_state:

```python
# Extract last assistant message from state["messages"]
messages = final_state.get("messages", [])
assistant_messages = [msg for msg in messages if msg.get("role") == "assistant"]
response = assistant_messages[-1]["content"] if assistant_messages else "No response"
return response  # String, not dict
```

## Configuration

Settings in `.env` (see `.env.example`):

```ini
# LLM
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.2
LLM_EMBEDDING_MODEL=text-embedding-3-small

# Slack
SLACK_BOT_TOKEN=xoxb-...
SLACK_APP_TOKEN=xapp-...

# Database
PG_HOST=localhost
PG_PORT=5432
PG_USER=postgresql
PG_PASSWORD=alpharius

# Confluence (RAG sources)
CONFLUENCE_URL=https://...
CONFLUENCE_USER_EMAIL=...
CONFLUENCE_API_TOKEN=...
CONFLUENCE_SPACE_KEY=...

# Application
OOR_API_URL=...
AGENT_MAX_ROUNDS=5
SPLITTER_CHUNK_SIZE=1000
SPLITTER_OVERLAP=100
```

## File Structure Reference

```
src/
├── agents/              # Domain agents (stateless proposers)
├── adapters/            # External service clients (LLM, APIs)
├── config.py            # Settings from .env
├── interfaces/          # Entry points (Slack, Web, CLI)
├── persistence/         # EventStore, EmbedStore
├── rag/                 # RAG pipeline (sources, parsers, steps)
├── runtime/             # Core engine (Engine, Reducer, GlobalState)
├── schemas/             # Events, types, models
└── tools/               # Tool executors, registry, operations

infra/
└── alembic/            # Database migrations
```

## Debugging

### View Event Log
```sql
-- Connect to DB
psql postgresql://postgresql:alpharius@localhost:5432

-- View events for a run
SELECT step, agent_name, event_type, payload
FROM state_transitions
WHERE run_id = '<run-uuid>'
ORDER BY step;

-- View snapshots
SELECT step, state
FROM state_snapshots
WHERE run_id = '<run-uuid>'
ORDER BY step;
```

### Replay Events

Since the system uses event sourcing, you can replay events to reconstruct state:

1. Load initial state from `runs` table
2. Load events from `state_transitions` ordered by step
3. Apply each event through reducer
4. Compare with snapshots to verify correctness

## Testing Philosophy

(Note: Test infrastructure appears to be in development)

When writing tests:
- Test reducer functions for determinism
- Test agent proposals with mocked state
- Verify event emission, not side effects
- Test tool executors independently
- Use event replay for integration tests