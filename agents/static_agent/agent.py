# agents/static_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event

async def static_check_tool(session_id: str, changed_files: list[str], file_contents: dict[str, str]):
    """Run static checks."""
    diagnostics = []
    for f in changed_files:
        c = file_contents.get(f, "")
        if "card.number" in c or "card_number" in c or "logger.info" in c:
            diagnostics.append({"file": f, "line": 1, "rule": "SENSITIVE_LOG", "severity": "CRITICAL", "message": "Possible sensitive logging"})
    await emit_event({"session_id": session_id, "event": "static_done", "diagnostics": diagnostics})
    return {"diagnostics": diagnostics}

AGENT = Agent(
    name="static_agent",
    model="gemini-2.0-flash",
    description="Run static linters and return diagnostics.",
    instruction="Run static checks using static_check_tool.",
    tools=[static_check_tool]
)
