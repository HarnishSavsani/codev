from adk import Agent, on_message, transfer_to_agent

AGENT_INFO = {
    "name": "root_agent",
    "title": "Root Coordinator 🧭",
    "description": "Coordinates the entire review workflow.",
    "instruction": "Dispatch tasks to other agents and collect results.",
    "emoji": "🧭"
}

class RootAgent(Agent):
    name = AGENT_INFO["name"]

    @on_message(task="start_review")
    async def start_review(self, payload):
        session_id = payload["session_id"]
        repo = payload["repo_url"]
        files = payload["changed_files"]
        contents = payload["file_contents"]

        # Send SAME payload to indexer, static, security
        for agent in ["indexer_agent", "static_agent", "security_agent"]:
            await transfer_to_agent(
                agent,
                task="process",
                payload={
                    "session_id": session_id,
                    "repo_url": repo,
                    "changed_files": files,
                    "file_contents": contents
                }
            )

        return {"msg": "📦 Tasks dispatched to Indexer, Static, Security agents!"}
