from src.runtime.state import GlobalState
from src.schemas.events.base import Event


def reducer(state: GlobalState, event: Event) -> GlobalState:
    new_state = state.copy()

    match event.event_type:

        case "domain_classified":
            new_state["domain"] = event.domain
            new_state["confidence"] = event.confidence
            new_state["severity"] = event.severity

        case "message_added":
            new_state["messages"].append({
                "role": event.role,
                "content": event.content,
            })

        case "next_agent_selected":
            new_state["next_agent"] = event.next_agent

    return new_state