import logging

from src.agents.base import Agent
from src.runtime.state import GlobalState
from src.schemas.events.base import UserRequestReceivedEvent
from src.tools.executors.rag_query import RagQueryToolExecutor
from src.tools.executors.offer_rank_snapshot import OfferRankSnapshotToolExecutor

logger = logging.getLogger(__name__)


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


    TODO: Design a reusable ToolExecutor registry (very clean next step)

    """


    def __init__(self, reducer, event_store, embed_store):
        self.reducer = reducer
        self.event_store = event_store
        self.embed_store = embed_store

        # registry pattern TOTO maybe extract it out into a ToolRegistry object
        self.tool_executors = [
            RagQueryToolExecutor(self.embed_store),
            OfferRankSnapshotToolExecutor()
        ]
        self.tool_executor_registry = {
            e.event_type: e for e in self.tool_executors
        }


    def run(self, agents: list[Agent], state: GlobalState):
        """
        The engine only stops looping when state changes in a way that prevents the same decision from being made again.
        No state change → no progress → infinite loop.
        If state does not change in a way that invalidates the same decision, the engine will loop forever.
        """
        run_id = self.event_store.create_run(state)
        step = 0
        state, step = self._user_request_received(state, step, run_id)

        while True:
            agent_name = state.get("next_agent")
            agent = self._resolve_agent(agent_name, agents)

            logger.debug("Using agent %s", agent)

            events = agent.step(state)
            if not events:
                break

            for event in events:
                step += 1

                # store original event
                self.event_store.append_events(
                    run_id=run_id,
                    step=step,
                    agent_name=agent.name,
                    events=[event],
                )

                # reduce the original event
                state = self.reducer(state, event)
                self.event_store.save_snapshot(run_id, step, state)

                # maybe execute a tool
                executor = self.tool_executor_registry.get(event.event_type)
                if executor:
                    tool_events = executor.execute(event)
                    for tool_event in tool_events:
                        step += 1
                        self.event_store.append_events(
                            run_id=run_id,
                            step=step,
                            agent_name="Engine",
                            events=[tool_event],
                        )
                        state = self.reducer(state, tool_event)
                        self.event_store.save_snapshot(run_id, step, state)

        return run_id, state


    @staticmethod
    def _resolve_agent(agent_name: str, agents: list[Agent]) -> Agent:
        for agent in agents:
            if agent.name == agent_name:
                return agent
        raise RuntimeError(f"No agent found for {agent_name}")

    def _user_request_received(self, state: GlobalState, step, run_id):
        # Ingress fact — always first
        user_request_received = UserRequestReceivedEvent(
            message=state["user_request"],
            user_name=state["user_name"],
            user_interface=state["user_interface"],
        )
        step += 1
        self.event_store.append_events(
            run_id=run_id,
            step=step,
            agent_name="Engine",
            events=[user_request_received],
        )

        state = self.reducer(state, user_request_received)
        self.event_store.save_snapshot(run_id, step, state)

        return state, step