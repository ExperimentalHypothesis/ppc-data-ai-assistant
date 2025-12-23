from src.runtime.state import GlobalState


def reducer(state: GlobalState, delta: dict) -> GlobalState:
    new_state = dict(state)

    for key, value in delta.items():
        if key == "messages":
            new_state.setdefault("messages", [])
            new_state["messages"].extend(value)
        else:
            new_state[key] = value

    return new_state
