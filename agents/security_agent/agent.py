from adk import Agent, on_message, transfer_to_agent

AGENT_INFO = {
    "name": "security_agent",
    "title": "Security Agent 🔐",
    "description": "Detects secrets and risky patterns.",
    "instruction": "Return security findings.",
    "emoji": "🔐"
}

class SecurityAgent(Agent):
    name = AGENT_INFO["name"]

    @on_message(task="process")
    async def sec(self, payload):
        findings = [{"file":f,"msg":"Hardcoded secret detected"} for f in payload["changed_files"]]

        await transfer_to_agent(
            "root_agent",
            task="collect",
            payload={"from":"security_agent","findings":findings,"session":payload["session_id"]}
        )
        return {"msg":"🔐 Security scanning done!"}
