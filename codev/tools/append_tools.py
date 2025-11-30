# tools/append_tools.py
from typing import Any, Dict

def append_to_state(state: Dict[str, Any], field: str, value: Any):
    """
    Append `value` to state[field] (list). Returns a confirmation dict.
    The ADK runtime will persist `state`.
    """
    if field not in state or not isinstance(state[field], list):
        state[field] = []
    state[field].append(value)
    return {"ok": True, "field": field, "len": len(state[field])}

def exit_loop(state: Dict[str, Any], reason: str = "completed"):
    """
    Signal to the loop agent that the loop should exit.
    ADK will detect this by checking state or return value.
    """
    state["_exit_loop"] = {"reason": reason}
    return {"ok": True, "exited": True, "reason": reason}
