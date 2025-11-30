# agents/indexer_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event
from tools.qdrant_tool import QdrantTool
from tools.neo4j_tool import Neo4jTool
from utils.aiignore import is_ignored
from sentence_transformers import SentenceTransformer

EMBED = SentenceTransformer("all-MiniLM-L6-v2")
qdrant = QdrantTool()
neo4j = Neo4jTool()

async def index_files_tool(session_id: str, repo_url: str, changed_files: list[str], file_contents: dict[str, str]):
    """Index changed files."""
    indexed = []
    for f in changed_files:
        if is_ignored(f):
            continue
        content = file_contents.get(f, "")
        if not content:
            continue
        vec = EMBED.encode(content).tolist()
        qdrant.upsert(repo_url, f, vec)
        neo4j.upsert_file(repo_url, f, meta={"indexed": True})
        indexed.append(f)
    await emit_event({"session_id": session_id, "event":"indexed", "files": indexed})
    return {"indexed_files": indexed}

AGENT = Agent(
    name="indexer_agent",
    model="gemini-2.0-flash",
    description="Chunks changed files and stores embeddings in Qdrant and Neo4j.",
    instruction="Index only changed files using index_files_tool.",
    tools=[index_files_tool]
)
