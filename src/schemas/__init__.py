"""
we have 3 different kind of pydantic schemas

1 - llm: validation boundary ( LLM input/output validation)
2 - events: persistence boundary (Immutable domain facts)
3 - state: runtime views ( Derived read models)

TODO add to readme
Guiding Principle

LLM models validate text.
Events record facts.
State is derived and disposable.

Naming conventions:
1 - <AgentName>LLM<Direction>  (eg. RequestClassificationLLMOutput)
2 - <ThingHappened>Event (eg. DomainClassifiedEvent
3 - <StateSlice>State (eg. ConversationState)
"""