from adk import Agent, on_message, transfer_to_agent

AGENT_INFO = {
    "name": "static_agent",
    "title": "Static Agent 🔍",
    "description": "Runs linting checks.",
    "instruction": "Return simple lint issues.",
    "emoji": "🔍"
}

class StaticAgent(Agent):
    name = AGENT_INFO["name"]

    @on_message(task="process")
    async def check(self, payload):
        issues = [{"file":f,"line":1,"msg":"Fake lint issue"} for f in payload["changed_files"]]

        await transfer_to_agent(
            "root_agent",
            task="collect",
            payload={"from": "static_agent", "issues": issues, "session": payload["session_id"]}
        )

        return {"msg": "🔍 Static checks completed!"}
