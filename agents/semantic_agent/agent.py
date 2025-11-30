from adk import Agent, on_message, transfer_to_agent
from tools.gemini_llm import GeminiLLM
import json

AGENT_INFO = {
    "name": "semantic_agent",
    "title": "Semantic Reviewer 🧠",
    "description": "Creates human-friendly reviews using Gemini.",
    "instruction": "Merge all findings and generate a beautiful emoji-packed review.",
    "emoji": "🧠"
}

class SemanticAgent(Agent):
    name = AGENT_INFO["name"]
    llm = GeminiLLM()

    @on_message(task="review")
    async def review(self, payload):
        static = payload.get("static",[])
        security = payload.get("security",[])
        index = payload.get("index",[])

        prompt = f"""
You are Codev 🧠🤖 — an AI expert code reviewer.

Static issues:
{json.dumps(static, indent=2)}

Security issues:
{json.dumps(security, indent=2)}

Indexed files:
{json.dumps(index, indent=2)}

Create a friendly review with emojis:
- 🎯 Summary
- ⚠️ Issues found
- 🔐 Security risks
- 🛠️ Suggestions
- 🩹 Proposed patch
"""

        result = self.llm.ask(prompt)

        await transfer_to_agent(
            "evaluator_agent",
            task="evaluate",
            payload={"session_id":payload["session"],"review":result}
        )

        return {"msg":"🧠 Semantic review created!", "review":result}
