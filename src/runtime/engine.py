import logging

from src.agents.base import Agent
from src.runtime.state import GlobalState
from src.schemas.events.base import UserRequestReceivedEvent
from src.tools.executors.rag_query import RagQueryToolExecutor
from src.tools.executors.offer_rank_snapshot import OfferRankSnapshotToolExecutor

logger = logging.getLogger(__name__)


class Engine:
    """
    Agents don’t “call tools”.
    Agents declare missing facts.
    The engine resolves them.

    Correct tool lifecycle:

    Agent observes state
        ↓
    Agent emits ToolCallRequestedEvent
        ↓
    Engine executes tool (side effect)
        ↓
    Engine emits <ToolResultReceived>Event
        ↓
    Reducer stores result in state
        ↓
    Agent runs again

    Tools live in the Engine, not in the agent. The mapping is 1:1
    RequestedEvent → Engine execution → ReceivedEvent
    The agent never sees the implementation.

    ---
    ANALOGY:
    •	Agent = witness
    •	Event = fact (a testimony)
    •	Engine = court clerk
    •	Reducer = the law
    •	GlobalState = the official case file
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
        self.tool_executor_registry = {e.event_type: e for e in self.tool_executors}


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
            logger.info("Using agent %s", agent_name)
            agent = self._resolve_agent(agent_name, agents)

            # agents read state and propose facts/events
            events = agent.propose(state)
            if not events:
                break

            # down here we process those events and auditlog them
            for event in events:
                step += 1

                # store the event (the Truth)
                self.event_store.append_events(
                    run_id=run_id,
                    step=step,
                    agent_name=agent.name,
                    events=[event],
                )

                # apply the event
                # GlobalState changes here
                state = self.reducer(state, event)

                # store the snapshot (derived view)
                self.event_store.save_snapshot(run_id, step, state)

                # maybe execute a tool
                executor = self.tool_executor_registry.get(event.event_type)
                if executor:
                    tool_events = executor.execute(event)
                    for tool_event in tool_events:
                        step += 1

                        # store the event (the Truth)
                        self.event_store.append_events(
                            run_id=run_id,
                            step=step,
                            agent_name="Engine",
                            events=[tool_event],
                        )

                        # apply the event
                        # GlobalState changes here
                        state = self.reducer(state, tool_event)

                        # store the snapshot (derived view)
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