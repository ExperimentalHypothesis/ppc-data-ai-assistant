# System Architecture & Design Philosophy

**"State is a derived representation of truth at a specific point in time."**

This document serves as the architectural record for the PPC On-call Assistant. It explains *why* the system is built this way, specifically regarding the choice of Event Sourcing over standard CRUD for LLM agents.

---

## 🧠 Core Philosophy: The Definition of State

In this architecture, **State** is not a database row that you update. It is a calculated result.

### 1. State is not stored as truth
We do not store the "current status" of a conversation as the authoritative record.
* **Stored:** The sequence of events (deltas) and the initial facts.
* **Derived:** The current context, decisions, and answers.

> **Invariant:** If you delete all derived data (snapshots), the system can reconstruct the exact state by replaying the event log.

### 2. The Three Forms of State

| Form | Location | Mutable? | Purpose |
| :--- | :--- | :--- | :--- |
| **Initial State** | `runs` table | ❌ No | The hard facts known before execution started (e.g., User Request). |
| **Derived State** | Memory (Runtime) | ⚠️ Ephemeral | The current context produced by `Reducer(State, Delta)`. |
| **Snapshot** | `state_snapshots` | ✅ Cache | A performance optimization to avoid replaying history from $t=0$. |

### 3. Monotonic Evolution
State only moves forward. We never "fix" a mistake in the database; we append a new event that corrects it. This provides a perfect audit trail of the AI's reasoning process.

---

## 🏗 System Components

### 1. The Engine (`src/runtime/engine.py`)
The sovereign authority of the system.
* **Role:** The Time Keeper.
* **Responsibilities:** Orchestrates the loop, persists events to the store, and triggers the Reducer.
* **Knowledge:** It knows *nothing* about the business domain (prompts, RAG, tools).

### 2. The Agents (`src/agents/`)
The place where LLM lives. The source of reasoning (and non-determinism).
* **Role:** The Proposer.
* **Constraints:** Agents **cannot** change state directly. They can only *propose* a change by returning a **Delta**.
* **Purity:** Agents are stateless. `Agent(State) -> Delta`.

### 3. The Reducer (`src/runtime/reducer.py`)
The logic of state evolution.
* **Role:** The Law.
* **Function:** `(Current State, Delta) -> New State`.
* **Properties:** Pure function, deterministic, synchronous.

### 4. The Global State (`src/runtime/state.py`)
The shape of truth.
* **Role:** The Schema.
* **Definition:** A strongly-typed structure (TypedDict/Pydantic) that defines exactly what information is available to Agents at any given time.
* **Content:** It holds the accumulated context: message history, current domain classification, slot values, and system flags.

### 5. The Event Store (`src/event_store/`)
The persistence layer.
* **Role:** The Scribe.
* **Tables:**
    * `runs`: The immutable request.
    * `state_transitions`: The append-only log of Deltas.
    * `state_snapshots`: Disposable cache.

### 6. The RAG Module (`src/rag/`)
The knowledge ingestion and retrieval subsystem.

**Used Pattern: Pipes and Filters (Ingestion Side)**

The ingestion process is modeled as a linear pipeline where data flows through a series of independent processing steps (Filters).

* **Source:** `LoadStep` (e.g., Pull from Confluence/Slack).
* **Filter 1:** `ParseStep` (Clean HTML, extract metadata).
* **Filter 2:** `SplitStep` (Chunk text into context windows).
* **Sink:** `EmbedStep` (Vectorize and persist to `pgvector`).

---

## 🧩 Dependency Rules

To maintain maintainability, we enforce strict architectural boundaries. Arrows mean “depends on / imports”.

![img.png](img.png)

### Rules
1.  **Dependencies only go downward.** Higher layers may import lower layers. Lower layers must not import higher ones.
2.  **Runtime & and Event store module is Domain-Agnostic.** Should be extractable as a library or 'framework core' without bringing along specific prompts, tools, or agentic logic.


---
### Diagram

```mermaid
graph TD
    
    subgraph "Core Runtime - Domain Agnostic"
        Engine -- "Persists Delta" --> Store[(Event Store)]
        Engine -- "Applies Delta" --> Reducer
        Reducer --> |Returns New| State[Global State]
    end

    subgraph "Domain Logic"
        Engine -- "Passes State" --> Agents
        Agents -- "Proposes" --> Delta
        Delta -- "Returns to" --> Engine
    end

    subgraph "RAG (Pipes & Filters)"
        Source --> Load
        Load --> Parse
        Parse --> Split
        Split --> Embed
        Embed --> VectorDB[(Vector Store)]
    end
    Agents -.-> VectorDB
    
    Interface["Interfaces (Slack/Web)"] --> Engine

```
---

## 🔄 Execution Flow (The Loop)

1.  **Input:** User sends a message via Slack.
2.  **Initialization:** Interface creates a `Run` with `Initial State`.
3.  **Rehydration:** Engine loads past events (if continuing) or starts fresh.
4.  **Agent Step:**
    * Agent observes `State`.
    * Agent generates a `Delta` (e.g., `{"thought": "Searching...", "tool": "search"}`).
5.  **Commit:** Engine saves `Delta` to `state_transitions`.
6.  **Reduce:** Engine applies `Delta` which updates state `NewState = Reducer(CurrentState, Delta)`.
7.  **Repeat:** The loop continues until a termination condition is met.

---

##  Why this complexity?
Standard "Memory-based" agents (storing chat history in a JSON column) suffer from Context Poisoning. If the agent hallucinates, that hallucination becomes permanent truth.

By using Event Sourcing we guarantee:

* Debuggability: We can replay a failed run step-by-step locally.
* Corrections: We can insert a "Correction Event" mid-stream to steer the agent without wiping memory.
* Audit: We know exactly why the agent took an action, not just the final result.