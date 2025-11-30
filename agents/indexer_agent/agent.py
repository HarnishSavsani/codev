from adk import Agent, on_message, transfer_to_agent
from tools.qdrant_tool import QdrantTool
from utils.aiignore import is_ignored
from sentence_transformers import SentenceTransformer

AGENT_INFO = {
    "name": "indexer_agent",
    "title": "Indexer Agent 📚",
    "description": "Embeds code, stores to Qdrant.",
    "instruction": "Process changed files, chunk them, embed, store vectors.",
    "emoji": "📚"
}

class IndexerAgent(Agent):
    name = AGENT_INFO["name"]
    embed = SentenceTransformer("all-MiniLM-L6-v2")

    def __init__(self):
        super().__init__()
        self.db = QdrantTool()

    @on_message(task="process")
    async def index(self, payload):
        session = payload["session_id"]
        repo = payload["repo_url"]
        files = payload["changed_files"]
        contents = payload["file_contents"]

        stored = []
        for path in files:
            if is_ignored(path):
                continue
            vec = self.embed.encode(contents[path]).tolist()
            self.db.store(repo, path, vec)
            stored.append(path)

        await transfer_to_agent(
            "root_agent",
            task="collect",
            payload={"from":"indexer_agent","stored_files":stored,"session":session}
        )

        return {"msg": f"📚 Indexed {len(stored)} files!"}
