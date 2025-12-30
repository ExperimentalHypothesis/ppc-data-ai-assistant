from src.agents.base import Agent
from src.schemas.events.base import RagDocument, RagResultReceivedEvent
from src.schemas.events.offer_rank import OfferRankSnapshotReceivedEvent, OfferRankSnapshot



def get_db_state(product_id):
    return {product_id: f"db called with {product_id}"}

def get_api_state(product_id):
    return {product_id: f"api called with {product_id}"}

def get_mongo_state(product_id):
    return {product_id: f"mongo called with {product_id}"}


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


    def run(self, agents, initial_state):
        run_id = self.event_store.create_run(initial_state)
        state = initial_state
        step = 0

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

                # Persist original event
                self.event_store.append_events(
                    run_id=run_id,
                    step=step,
                    agent_name=agent.name,
                    events=[event],
                )

                # Tool execution lives HERE
                if event.event_type == "offer_rank_snapshot_requested":
                    product_id = event.product_id

                    # TODO implement this
                    snapshot = OfferRankSnapshot(
                        db_state=get_db_state(product_id),
                        api_state=get_api_state(product_id),
                        mongo_state=get_mongo_state(product_id),
                    )
                    tool_event = OfferRankSnapshotReceivedEvent(snapshot=snapshot)
                    print(tool_event)
                    print("here")
                    step += 1
                    self.event_store.append_events(
                        run_id=run_id,
                        step=step,
                        agent_name="Engine",
                        events=[tool_event],
                    )

                    state = self.reducer(state, tool_event)
                    self.event_store.save_snapshot(run_id, step, state)
                    continue

                if event.event_type == "rag_query_requested":
                    docs = self.embed_store.search(
                        query=event.query,
                        top_k=event.top_k,
                    )

                    tool_event = RagResultReceivedEvent(
                        documents=[
                            RagDocument(
                                content=doc.page_content,
                                metadata=doc.metadata,
                            ) for doc in docs
                        ]
                    )

                    step += 1
                    self.event_store.append_events(
                        run_id=run_id,
                        step=step,
                        agent_name="Engine",
                        events=[tool_event],
                    )

                    state = self.reducer(state, tool_event)
                    self.event_store.save_snapshot(run_id, step, state)
                    continue

                state = self.reducer(state, event)
                self.event_store.save_snapshot(run_id, step, state)

        return run_id, state


    @staticmethod
    def _resolve_agent(agent_name: str, agents: list[Agent]) -> Agent:
        for agent in agents:
            if agent.name == agent_name:
                return agent
        raise RuntimeError(f"No agent found for {agent_name}")
