# PPC Data Oncall Asistent :: Event‑Sourced Agent Engine

This document explains why this system is designed the way it is, what problems it solves, and how the individual components fit together. It is intentionally extensive: this is not a usage README, but an architectural record.

## Foundational Concept: State Model & Lifecycle

This might look like an agentic framework, but it is not.
It is a deterministic execution engine for non-deterministic reasoning.

A typical agent framework promises:
* •	routing between agents
* •	memory
* •	tools
* •	planning
* •	orchestration

The problem is that it does not solve:
* •	truth
* •	time
* •	replay
* •	auditability

This system is built around a very strict and intentional definition of **State**. Understanding this section is essential before reading the rest of the document. 

In this architecture, state is not a database model, not a table, and not a mutable record.

> **State is a derived representation of truth at a specific point in time.**

It exists only as the result of applying ordered events (deltas) to an initial set of facts.

---

### State is not stored

A fundamental rule of this system is:

> **State is never stored as authoritative truth.**

What *is* stored:
- The initial facts (eg. a 'slack request')
- The sequence of proposed changes (events / deltas)

What is *derived*:
- The current state
- Status
- Domain decisions
- Any higher‑level interpretation

If you delete all derived data, the system can always reconstruct state from scratch.

---

### The three forms of state

State exists in exactly three forms, each with a different purpose and authority level.

#### 1️⃣ Initial State (Fact)

Stored in the `runs` table as `initial_state`.

Properties:
- Written once
- Never mutated
- Contains only **facts**, never interpretations

Example:
```json
{
  "request": "I was charged twice",
  "user_name": "Alice",
  "interface": "slack"
}
```

This answers the question:
> *What was known to be true before any reasoning happened?*

---

#### 2️⃣ Derived State (Ephemeral)

Derived state exists:
- Only in memory
- Inside the engine
- During execution or replay

It is produced by repeatedly applying deltas:

```python
state = initial_state
for delta in deltas:
    state = reducer(state, delta)
```

Properties:
- Deterministic
- Recomputable
- Disposable

This is the **actual current state** of the system, but it is never stored as truth.

---

#### 3️⃣ Snapshot State (Cache)

Stored in the `state_snapshots` table.

Properties:
- One snapshot per run
- Overwritten on each step
- Optional
- Non‑authoritative

Snapshots exist only to answer:
> *“What is the latest known state without replaying the entire history?”*

If all snapshots are deleted, nothing breaks.

---

### State evolves monotonically

State only moves **forward in time**.

There is:
- No rollback
- No in‑place update
- No mutation outside the reducer

Every change creates a new delta and a new derived state:

```
initial_state
  ↓
delta₁ → state₁
  ↓
delta₂ → state₂
  ↓
delta₃ → state₃
```

This property is what enables full auditability and replay.

---

### Deltas are not state

A delta is **not** the new state.

A delta is a *claim* made by an Agent (LLM) at a specific moment in time.

Example delta:
```json
{
  "domain": "payment"
}
```

Meaning:
> “At this point in time, this agent believes the domain is payment.”

---

State is the unit of reasoning. Agents reason about **state**, not tables. Tables are an implementation detail.

### Why this matters

Treating state as derived, ephemeral, and replayable is what makes this system:
- Debuggable
- Auditable
- Evolvable
- Safe for non‑deterministic LLM behavior

## 3 things to know it all

If you understand:

- who is allowed to change state?  (the engine)
- where truth lives? (in the derived state)
- how to replay everything? (from `state_transitions` table)

then you understand this system perfectly well.

## Repo structure and high-level dependency diagram

Arrows mean “depends on / imports”.
 
![img_1.png](img_1.png)

[//]: # (And separately, orthogonal to all of this.)
[//]: # (![img_2.png]&#40;img_2.png&#41;)
[//]: # ()
[//]: # (Infrastructure is used by many layers, but owns nothing.)

### The rules (this is the important part)

#### Rule 1: Dependencies only go downward

Higher layers may import lower layers.  Lower layers must not import higher ones.

Benefits:

* •	no cycles
* •	testability
* •	extractability later

#### Rule 2: Runtime (the 'framework' core) knows nothing about the app domain

The does not know:
*  •	agents
*  •	prompts
*  •	RAG
*  •	domains or interfaces

It only knows:
*  •	state
*  •	deltas
*  •	reducer
*  •	event store

#### Rule 3: Event store is NOT database code
Event store:
* 	•	defines append semantics
* 	•	defines replay semantics
* 	•	defines immutability

Database:
*  •	defines tables
*  •	defines columns
*  •	defines migrations



## 4. Separation of concerns

| Component    | Responsibility                       |
|---------------|--------------------------------------|
| Interface     | Extract input, start a run, render output |
| Engine        | Own execution order, state evolution |
| Agents        | Propose meaning (deltas)             |
| Reducer       | Apply deltas deterministically       |
| Event Store   | Persist immutable facts              |


## Main Components description

### Interfaces (Slack, HTTP, etc.)

Interfaces are thin adapters.

They:

* Extract input
* Create initial state
* Trigger engine
* Render projections

They do not:

* Orchestrate logic
* Persist data
* Interpret meaning

### Agents
They are the only place where LLM call (non-deterministic behavior) takes place. 
They have domain knowledge and access to tools. 

By design agents are intentionally powerless:

* They cannot write to the database
* They cannot control execution order
* They cannot see the future
* They only observe state and propose deltas (from their LLM interaction).

This makes agents:

* Testable
* Replaceable
* Replayable
* Auditable

### Global State

State only changes via the reducer in the Engine. State is the central idea of this design.

### Reducer

The reducer is the only thing that can mutate state. 

It makes it:

* Deterministic
* Replayable
* Easy to reason about
* Easy to version


### 5.4. Event Store (Persistence Layer)

The CRUD layer in this system is represented as an Event Store. Intentionally, the Event Store has no domain knowledge. 

What it does: 

* Creates runs (requests)
* Appends transitions (events/deltas)
* Stores snapshots (cache)
* Loads data for replay

### 5.5 The Tables

There are only 3 DB tables that are domain agnostic.

- `runs` Written once, never mutated. Contains the initial state.
- `state_transitions` The source of truth. It is an immutable event log. Each row answers: What happened? When? In what order? What exactly changed?
- `state_snapshots` Snapshots are cache, not truth. Can be deleted and rebuilt. One row per run.

Concepts like:

* user_requests
* request_classifications
* status

Are derived projections, not stored state.

They can be implemented as:

* SQL views
* Materialized views
* Read models

Truth remains in the event log.

**We do not store answers. We store how the system arrived at them.**


### 5.6 Engine
The engine governs time and state evolution. It is the highest-level component with a sovereign authority. 

The engine:

* Creates the run
* Executes agents in order
* Applies reducer
* Persists transitions
* Updates snapshot

## 6. Replayability

Because all transitions are stored:

```
state = initial_state
for transition in transitions:
    state = reducer(state, transition.delta)
```
This enables:

* Debugging
* Auditing
* Reprocessing with new logic
* "What‑if" analysis
* Deterministic tests

Replayability is one of the main reason this architecture exists.


## 7. Summary

* Event‑sourced
* Reducer‑based
* Agent‑agnostic
* Replayable
* Auditable
* Minimal abstractions

This is the smallest architecture that remains correct as the system grows.

----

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

## Configuration

1.  **Create a `.env` file** in the root directory of the project from the exampled `.env.example` file.

2. **Run postgresql database**
```bash
make up-d
make tables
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
