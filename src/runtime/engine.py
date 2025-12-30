from src.agents.base import Agent
from src.runtime.tools import ToolRegistry
from src.runtime.tool_executors import OfferRankSnapshotExecutor, RagQueryExecutor
from src.runtime.event_processor import EventProcessor


class Engine:
    """
    Notice:
        •	engine owns step
        •	engine owns state mutation
        •	agents are interchangeable
        •	persistence is orthogonal
        •	Engine doesn’t know SQL
        •	Engine doesn’t know Postgres
        •	Engine doesn’t know tables
        •	Engine is deterministic and replayable

        Agenti navrhují změny. Engine řídí jejich aplikaci v čase. Stav je pravda.

        ANALOGIE:
        •	Agent = svědek
        •	Delta = výpověď
        •	Engine = soudní zapisovatel
        •	Reducer = zákon
        •	Stav = oficiální spis


        Engine nic nevi.
        Agent nic nemuze.
        Reducer je jediny zakon.


        Correct tool lifecycle

        Agent observes state
        ↓
        Agent emits ToolCallRequestedEvent
        ↓
        Engine executes tool (side effect)
        ↓
        Engine emits ToolResultReceivedEvent
        ↓
        Reducer stores result in state
        ↓
        Agent runs again
        ↓
        Agent produces business events

        Agents don’t “call tools”.
        Agents declare missing facts.
        The engine resolves them.

        Tools live in the Engine, not in the agent.
        The mapping is 1:1
        RequestedEvent → Engine execution → ReceivedEvent
        The agent never sees the implementation.

        ---
        Agents detect missing facts
        Engine materializes facts
        Reducer makes facts official
        LLM only explains facts
        ---
    """

    def __init__(self, reducer, event_store, embed_store):
        self.reducer = reducer
        self.event_store = event_store
        self.embed_store = embed_store
        
        self.tool_registry = ToolRegistry()
        self.tool_registry.register(OfferRankSnapshotExecutor())
        self.tool_registry.register(RagQueryExecutor())
        
        self.event_processor = EventProcessor(
            self.tool_registry,
            event_store,
            reducer
        )


    def run(self, agents, initial_state):
        run_id = self.event_store.create_run(initial_state)
        state = initial_state
        step = 0
        
        context = {'embed_store': self.embed_store}

        """
        The engine only stops looping when state changes in a way that prevents the same decision from being made again.
        No state change → no progress → infinite loop.

        If state does not change in a way that invalidates the same decision, the engine will loop forever.

        """
        while True:
            agent_name = state.get("next_agent")
            print(agent_name)
            agent = self._resolve_agent(agent_name, agents)

            events = agent.step(state)
            if not events:
                break

            for event in events:
                step += 1
                state, step = self.event_processor.process_event(
                    event, run_id, step, agent.name, state, context
                )

        return run_id, state




    @staticmethod
    def _resolve_agent(agent_name: str, agents: list[Agent]) -> Agent:
        for agent in agents:
            if agent.name == agent_name:
                return agent
        raise RuntimeError(f"No agent found for {agent_name}")
