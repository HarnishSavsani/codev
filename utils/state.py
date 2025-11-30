# utils/state.py
import logging

_STATE = {}
logger = logging.getLogger("state")

async def set_state(session_id: str, state: dict):
    _STATE[session_id] = state
    logger.info(f"State set for {session_id}")

async def get_state(session_id: str):
    return _STATE.get(session_id, {})

async def emit_event(event: dict):
    logger.info(f"Event: {event}")
