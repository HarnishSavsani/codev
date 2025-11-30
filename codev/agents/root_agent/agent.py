# agents/root_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event, set_state, get_state
import hashlib

async def start_review_tool(repo_url: str, mr_id: int, changed_files: list[str], file_contents: dict[str, str]):
    """
    Start a review session.
    """
    session_id = f"{mr_id}-{hash(repo_url) & 0xffff}"
    session = {"session_id": session_id, "repo": repo_url, "mr_id": mr_id, "status": "dispatched", "results": {}}
    await set_state(session_id, session)
    await emit_event({"session_id": session_id, "event": "review_started", "repo": repo_url, "mr_id": mr_id})
    
    # We return the session_id so the agent can use it
    return {"session_id": session_id, "status": "initialized"}

AGENT = Agent(
    name="root_agent",
    model="gemini-2.0-flash",
    description="Root coordinator for Codev. Starts review sessions and manages state.",
    instruction="""
    You are the Root Agent.
    When you receive a request to start a review (with repo_url, mr_id, etc.):
    1. Call start_review_tool to initialize the session.
    2. Then transfer to 'pipeline_agents' with the session details.
    3. The pipeline will return results (index, static, security).
    4. Then transfer to 'semantic_agent' with the aggregated results.
    5. Finally, transfer to 'evaluator_agent'.
    """,
    tools=[start_review_tool, transfer_to_agent]
)
