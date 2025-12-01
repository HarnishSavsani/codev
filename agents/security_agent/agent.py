# agents/security_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event

async def security_check_tool(session_id: str, changed_files: list[str], file_contents: dict[str, str]):
    """Run security checks."""
    findings = []
    for f in changed_files:
        c = file_contents.get(f, "")
        if "STRIPE_KEY" in c or "sk_live_" in c or "sk_test_" in c:
            findings.append({"file": f, "line": 1, "issue": "HARDCODED_SECRET", "severity": "CRITICAL", "message": "Hardcoded Stripe key"})
    await emit_event({"session_id": session_id, "event": "security_done", "findings": findings})
    return {"findings": findings}

AGENT = Agent(
    name="security_agent",
    model="gemini-1.5-flash",
    description="Secret detection and security heuristics.",
    instruction="Run security checks using security_check_tool.",
    tools=[security_check_tool]
)
