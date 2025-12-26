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
    """

    def __init__(self, reducer, store):
        self.reducer = reducer
        self.store = store

    def run(self, agents, initial_state):
        run_id = self.store.create_run(initial_state)

        state = initial_state
        step = 0

        for agent in agents:
            events = agent.step(state)
            print(events)
            if not events:
                continue

            step += 1

            # Persist events (facts)
            self.store.append_events(
                run_id=run_id,
                step=step,
                agent_name=agent.__class__.__name__,
                events=events,
            )

            # Apply events deterministically
            for event in events:
                state = self.reducer(state, event)

            self.store.save_snapshot(run_id, step, state)

        return run_id, state