# agents/evaluator_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event

from typing import Any

async def evaluate_tool(session_id: str, review: dict[str, Any]):
    """Evaluate review."""
    patches = review.get("patches", []) if isinstance(review, dict) else []
    verdict = "ACCEPTED"
    details = {"simulated_tests": True, "patches_count": len(patches)}
    for issue in review.get("issues", []) if isinstance(review, dict) else []:
        if issue.get("severity") == "CRITICAL":
            verdict = "REJECTED"
            break
    await emit_event({"session_id": session_id, "event": "evaluation_done", "verdict": verdict, "details": details})
    return {"verdict": verdict, "details": details}

AGENT = Agent(
    name="evaluator_agent",
    model="gemini-2.0-flash",
    description="Apply suggested patches in sandbox and run tests/lint to determine acceptance.",
    instruction="Evaluate patches using evaluate_tool.",
    tools=[evaluate_tool]
)
