from typing import Any, Dict
from src.runtime.tools import ToolRegistry


class EventProcessor:
    def __init__(self, tool_registry: ToolRegistry, event_store, reducer):
        self.tool_registry = tool_registry
        self.event_store = event_store
        self.reducer = reducer
    
    def process_event(self, event, run_id: str, step: int, agent_name: str, state: Dict[str, Any], context: Dict[str, Any]) -> tuple[Dict[str, Any], int]:
        self.event_store.append_events(
            run_id=run_id,
            step=step,
            agent_name=agent_name,
            events=[event],
        )
        
        tool_events = self.tool_registry.execute_tool(event, context)
        
        if tool_events:
            return self._handle_tool_events(tool_events, run_id, step, state)
        else:
            new_state = self.reducer(state, event)
            self.event_store.save_snapshot(run_id, step, new_state)
            return new_state, step
    
    def _handle_tool_events(self, tool_events, run_id: str, step: int, state: Dict[str, Any]) -> tuple[Dict[str, Any], int]:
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
        return state, step