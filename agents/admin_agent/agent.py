# agents/admin_agent/agent.py
from google.adk.agents import Agent
from utils.state import get_state

async def get_session_tool(session_id: str):
    """Get session state."""
    return await get_state(session_id)

AGENT = Agent(
    name="admin_agent",
    model="gemini-2.0-flash",
    description="Admin agent to fetch session state and metadata for debugging.",
    instruction="Use get_session_tool to inspect state.",
    tools=[get_session_tool]
)
