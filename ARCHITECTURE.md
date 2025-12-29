# System Architecture & Design Philosophy

**"State is a derived representation of truth at a specific point in time."**

This document serves as the architectural record for the PPC On-call Assistant. It explains *why* the system is built this way, specifically regarding the choice of Event Sourcing over standard CRUD for LLM agents.

---

## 🧠 Core Philosophy: The Definition of State

In this architecture, **State** is not a database row that you update. It is a calculated result.

### 1. State is not stored as truth
We do not store the "current status" of a conversation as the authoritative record.
* **Stored:** The sequence of events and the initial facts.
* **Derived:** The current context, decisions, and answers.

> **Invariant:** If you delete all derived data (snapshots), the system can reconstruct the exact state by replaying the event log.

### 2. The Three Forms of State

| Form | Location | Mutable? | Purpose                                                             |
| :--- | :--- | :--- |:--------------------------------------------------------------------|
| **Initial State** | `runs` table | ❌ No | The hard facts known before execution started (e.g., User Request). |
| **Derived State** | Memory (Runtime) | ⚠️ Ephemeral | The current context produced by `Reducer(State, Event)`.            |
| **Snapshot** | `state_snapshots` | ✅ Cache | A performance optimization to avoid replaying history from $t=0$.   |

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
* **Constraints:** Agents **cannot** change state directly. They can only *propose* a change by returning a **Event**.
* **Purity:** Agents are stateless. `Agent(State) -> Events`.

### 3. The Reducer (`src/runtime/reducer.py`)
The logic of state evolution.
* **Role:** The Law.
* **Function:** `(Current State, Event) -> New State`.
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
    * `state_transitions`: The append-only log of Events.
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
        Engine -- "Persists Events" --> Store[(Event Store)]
        Engine -- "Applies Events" --> Reducer
        Reducer --> |Returns New| State[Global State]
    end

    subgraph "Domain Logic"
        Engine -- "Passes State" --> Agents
        Agents -- "Proposes" --> Event
        Event -- "Returns to" --> Engine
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
    * Agent generates a `Event` (e.g., `{"thought": "Searching...", "tool": "search"}`).
5.  **Commit:** Engine saves `Event` to `state_transitions`.
6.  **Reduce:** Engine applies `Event` which updates state `NewState = Reducer(CurrentState, Event)`.
7.  **Repeat:** The loop continues until a termination condition is met.


## Agents and tool calling
In an event-sourcing architecture, it's crucial to keep agents deterministic and free of side effects. Direct tool
  calls would violate this principle. Instead, we can integrate tool calling by treating them as a series of events.

  Here is a high-level overview of the pattern:

   1. Agent Requests a Tool Call: The agent's role is to determine when a tool is needed based on the current state.
      When it identifies a missing piece of information, it doesn't call the tool directly. Instead, it emits a
      ToolCallRequestedEvent. This event is a declaration of need, specifying the tool's name and its arguments.

   2. Engine Executes the Tool: A separate component, "Engine" or "Tool Executor," is
      responsible for handling these events. It listens for ToolCallRequestedEvents, executes the corresponding tool
      (the side effect), and captures the output.

   3. Engine Emits Result: After the tool runs, the engine emits a ToolResultReceivedEvent containing the outcome of
      the tool execution.

   4. State Is Updated: A "Reducer" function takes the ToolResultReceivedEvent and updates the global state with the
      new information.

   5. Agent Re-runs with Updated State: The agent's step function is invoked again. This time, the state contains the
      necessary information (e.g., product_details). The agent can now proceed with its core logic, such as calling
      the LLM to rank offers and emitting the final OffersRankedEvent.

  This ensures that agents are pure functions: their output (a list of events) depends only on their input
  (the state). This makes your system replayable, testable, and easier to reason about. As your code comments
  suggest, "Agents don’t 'call tools'. Agents declare missing facts. The engine resolves them."



## Canonical rule

Any interaction with external, mutable systems must be modeled as events executed by the engine.

That includes:
	•	RAG
	•	APIs
	•	databases
	•	tools
	•	clocks
	•	randomness

LLMs are already non-deterministic, but:
	•	their inputs must be deterministic
	•	their outputs must be recorded

In this architecture:
	•	LLMs never execute tools
	•	Agents never execute tools
	•	Tools are not schemas
	•	Tools are engine capabilities

---

##  Why this complexity?
Standard "Memory-based" agents (storing chat history in a JSON column) suffer from Context Poisoning. If the agent hallucinates, that hallucination becomes permanent truth.

By using Event Sourcing we guarantee:

* Debuggability: We can replay a failed run step-by-step locally.
* Corrections: We can insert a "Correction Event" mid-stream to steer the agent without wiping memory.
* Audit: We know exactly why the agent took an action, not just the final result.


---