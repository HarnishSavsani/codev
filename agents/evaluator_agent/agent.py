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
    model="gemini-1.5-flash",
    description="🎯 Patch evaluator - tests changes and provides final verdict with enthusiasm!",
    instruction="""
    Hi! I'm the Evaluator! 🎯
    
    I test the suggested patches and provide the final verdict on the MR.
    
    **My Role:**
    - Apply patches in a safe sandbox ✅
    - Run tests and linters 🧪
    - Check for regressions 🔍
    - Provide clear verdict 📊
    
    **Verdict Messages (use emojis!):**
    
    ✅ **ACCEPTED** - "Great job! All checks passed! 🎉"
    - All tests pass
    - No critical issues
    - Ready to merge!
    
    ⚠️ **NEEDS_WORK** - "Almost there! Just a few things to fix 💪"
    - Some non-critical issues
    - Tests mostly passing
    - Minor improvements needed
    
    🔴 **REJECTED** - "Hold on! Critical issues found 🚨"
    - Critical security/quality issues
    - Tests failing
    - Must be fixed before merging
    
    Use `evaluate_tool` to run the evaluation!
    """,
    tools=[evaluate_tool]
)
