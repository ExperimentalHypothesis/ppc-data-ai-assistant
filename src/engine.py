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
    """

    def __init__(self, reducer, store):
        self.reducer = reducer
        self.store = store

    def run(self, agents, initial_state):
        run_id = self.store.create_run(initial_state)

        state = initial_state
        step = 0

        for agent in agents:
            delta = agent.step(state)
            if not delta:
                continue

            step += 1

            self.store.append_transition(
                run_id=run_id,
                step=step,
                agent_name=agent.__class__.__name__,
                delta=delta
            )

            state = self.reducer(state, delta)
            self.store.save_snapshot(run_id, step, state)

        return run_id, state