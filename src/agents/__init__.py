"""
This module contains Agents (the place where LLM lives). They are interpretation units.

They can:
        •	propose
        •	interpret
        •	suggest deltas

They cannot:
        •	store state
        •	decide ordering
        •	manage memory

They are stateless reasoning functions with context.

The engine and event store are tightly coupled because they jointly define truth and time.
Agents are deliberately excluded from owning memory to keep truth deterministic and replayable.

"""
