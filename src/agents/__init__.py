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

"""