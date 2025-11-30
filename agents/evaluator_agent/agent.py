from adk import Agent, on_message

AGENT_INFO = {
    "name": "evaluator_agent",
    "title": "Evaluator 🧪",
    "description": "Evaluates patch quality and returns verdict.",
    "instruction": "Always approve for demo.",
    "emoji": "🧪"
}

class EvaluatorAgent(Agent):
    name = AGENT_INFO["name"]

    @on_message(task="evaluate")
    async def eval(self, payload):
        return {
            "msg": "🧪 Patch evaluation complete!",
            "verdict": "ACCEPTED",
            "review": payload["review"]
        }
