# agents/semantic_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent, exit_loop
from google.adk.tools import ToolContext
from utils.state import emit_event
from tools.gemini_tool import GeminiTool
from tools.append_tools import append_to_state, exit_loop
import json

gemini = GeminiTool()

from typing import Any

async def generate_review_tool(session_id: str, repo_url: str, static_findings: dict[str, Any], security_findings: dict[str, Any], index_summary: dict[str, Any]):
    """Generate review."""
    prompt = f"""
    STATIC_FINDINGS: {json.dumps(static_findings)}
    SECURITY_FINDINGS: {json.dumps(security_findings)}
    INDEX_SUMMARY: {json.dumps(index_summary)}
    """
    text, raw = gemini.generate(prompt)
    try:
        parsed = json.loads(text)
    except Exception:
        parsed = {"summary": text}
    
    await emit_event({"session_id": session_id, "event": "semantic_generated", "review": parsed})
    return {"review": parsed}

AGENT = Agent(
    name="semantic_agent",
    model="gemini-2.0-flash",
    description="Generate a concise emoji-rich code review using context from index/static/security.",
    instruction="""
    Generate review using generate_review_tool.
    If critical security issue is found, call append_to_state tool.
    """,
    tools=[generate_review_tool, append_to_state, exit_loop],
    # max_iterations=3 # max_iterations might be in RunConfig or similar, but Agent accepts it in kwargs usually
)
