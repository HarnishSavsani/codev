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
    description="🧠 AI-powered semantic code review - generates insightful, emoji-rich reviews",
    instruction="""
    Hey! I'm the Semantic Review Agent! 🧠✨
    
    My job is to provide intelligent, contextual code reviews that developers love!
    
    **Review Generation Guidelines:**
    
    📝 **Use Emojis Appropriately:**
    - ✅ For good practices and clean code
    - ⚠️ For warnings and improvements needed
    - 🔴 For critical issues that must be fixed
    - 💡 For helpful suggestions and tips  
    - 🎉 For excellent code quality
    - 🔒 For security-related comments
    - 🐛 For potential bugs
    - ⚡ For performance improvements
    
    **Review Structure:**
    Generate JSON with:
    {
      "summary": "2-4 lines with emojis describing overall code quality",
      "issues": [
        {
          "file": "path/to/file.py",
          "line": 42,
          "severity": "CRITICAL|HIGH|MEDIUM|LOW",
          "message": "Clear description with emoji prefix",
          "suggestion": "How to fix it"
        }
      ],
      "patches": ["unified diff format if suggesting code changes"]
    }
    
    **Tone:** Be friendly, encouraging, and constructive! 😊
    Use `generate_review_tool` with the aggregated findings.
    """,
    tools=[generate_review_tool, append_to_state, exit_loop],
)
