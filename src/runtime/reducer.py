from src.runtime.state import GlobalState
from src.schemas.events.base import Event


def reducer(state: GlobalState, event: Event) -> GlobalState:
    """
    This is the only place where *the TRUTH* can change.

    Its responsibility is huge and so by design it is a 'trivially simple' function.
    The simplicity is a feature, not a limitation.
    It should stay this dumb forever.

    It answers one question:
        “Given that this fact (Event) is true, what does the world (State) look like?”


    State is a serialized projection of reality. It has to contain only primitives.
    State must not depend on class definitions

    ONLY affects snapshots, never events.

    1.	Reducer never talks to DB
	2.	Reducer never calls services
	3.	Reducer never mutates events
	4.	Reducer only describes state transitions
	5.	Reducer must be pure & deterministic

	ALL FIELDS HAVE TO BE JSON-SERIALIZABLE
    """
    new_state = state.copy()

    match event.event_type:

        # preparsing
        case "input_pre_parsed":
            if event.product_id is not None:
                new_state["product_id"] = str(event.product_id)

            if event.shop_id is not None:
                new_state["shop_id"] = str(event.shop_id)

        # ingress
        case "user_message_received": # TODO fix - chybi event_type tohoto typu
            new_state["user_request"] = event.message
            new_state["user_name"] = event.user_name
            new_state["user_interface"] = event.user_interface

        case "message_added":
            new_state.setdefault("messages", []).append(
                {
                    "role": event.role,
                    "content": event.content,
                }
            )

        case "next_agent_selected":
            new_state["next_agent"] = event.next_agent


        case "rag_query_requested":
            pass

        case "rag_result_received":
            new_state["rag_documents"] = [i.model_dump(mode="json") for i in event.documents]

        # Payment specific
        case "payment_plan_proposed":
            new_state["payment_plan"] = {
                "title": event.title,
                "steps": [step.model_dump() for step in event.steps],
                "reasoning": event.reasoning,
            }

        # offer rank specific
        case "offer_rank_snapshot_received":
            new_state["offer_rank_snapshot"] = event.snapshot.model_dump(mode="json")

        case "offer_rank_diagnosis_proposed":
            new_state["offer_rank_diagnosis"] = {
                "root_cause": event.root_cause,
                "is_expected_behavior": event.is_expected_behavior,
                "reasoning": event.reasoning,
                "suggested_next_step": event.suggested_next_step,
            }

    return new_state