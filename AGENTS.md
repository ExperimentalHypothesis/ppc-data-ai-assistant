 In an event-sourcing architecture, it's crucial to keep agents deterministic and free of side effects. Direct tool
  calls would violate this principle. Instead, you can integrate tool calling by treating them as a series of events.

  Here is a high-level overview of the pattern, which is already reflected in your OfferRankAgent implementation:

   1. Agent Requests a Tool Call: The agent's role is to determine when a tool is needed based on the current state.
      When it identifies a missing piece of information, it doesn't call the tool directly. Instead, it emits a
      ToolCallRequestedEvent. This event is a declaration of need, specifying the tool's name and its arguments.

       * Your current implementation does this correctly in `OfferRankAgent.step` by checking for `product_details`
         and emitting a `ToolCallRequestedEvent` if it's missing.

   2. Engine Executes the Tool: A separate component, which you can think of as an "Engine" or "Tool Executor," is
      responsible for handling these events. It listens for ToolCallRequestedEvents, executes the corresponding tool
      (the side effect), and captures the output.

   3. Engine Emits Result: After the tool runs, the engine emits a ToolResultReceivedEvent containing the outcome of
      the tool execution.

   4. State Is Updated: A "Reducer" function takes the ToolResultReceivedEvent and updates the global state with the
      new information. For example, it could add the product details to the state.

   5. Agent Re-runs with Updated State: The agent's step function is invoked again. This time, the state contains the
      necessary information (e.g., product_details). The agent can now proceed with its core logic, such as calling
      the LLM to rank offers and emitting the final OffersRankedEvent.

  This ensures that your agents are pure functions: their output (a list of events) depends only on their input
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
