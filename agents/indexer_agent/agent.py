# agents/indexer_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event
from tools.qdrant_tool import QdrantTool
from tools.neo4j_tool import Neo4jTool
from tools.repo_checker import RepoChecker
from tools.gitlab_tool import GitLabTool
from utils.aiignore import is_ignored
from sentence_transformers import SentenceTransformer
from typing import Any

EMBED = SentenceTransformer("all-MiniLM-L6-v2")
qdrant = QdrantTool()
neo4j = Neo4jTool()
repo_checker = RepoChecker()
gitlab_tool = GitLabTool()

async def check_repo_indexed_tool(repo_url: str) -> dict[str, Any]:
    """Check if repository is already indexed."""
    is_indexed = repo_checker.is_repo_indexed(repo_url)
    
    if is_indexed:
        stats = repo_checker.get_repo_stats(repo_url)
        return {
            "indexed": True,
            "stats": stats,
            "message": f"📁 This repo is already indexed! ({stats['unique_files']} files, {stats['total_chunks']} chunks)"
        }
    else:
        return {
            "indexed": False,
            "message": "📥 This repo hasn't been indexed yet. Ready to start indexing!"
        }

async def index_full_repo_tool(repo_url: str, overwrite: bool = False) -> dict[str, Any]:
    """
    Index entire repository (not just changed files). 
    
    This fetches ALL files from the repo and indexes them.
    Use overwrite=True to delete existing index first.
    """
    if overwrite:
        # Delete existing index
        deleted = repo_checker.delete_repo_index(repo_url)
        if deleted:
            await emit_event({"event": "index_deleted", "repo": repo_url})
    
    # For now, return a placeholder
    # In production, this would:
    # 1. Clone/fetch the repo via GitLab API
    # 2. Walk all files
    # 3. Filter with .aiignore
    # 4. Create embeddings
    # 5. Store in Qdrant + Neo4j
    
    return {
        "success": True,
        "message": "🚧 Full repo indexing not yet implemented. Use MR-based indexing for now.",
        "repo_url": repo_url
    }

async def delete_repo_index_tool(repo_url: str) -> dict[str, Any]:
    """Delete all indexed data for a repository."""
    deleted = repo_checker.delete_repo_index(repo_url)
    
    if deleted:
        await emit_event({"event": "index_deleted", "repo": repo_url})
        return {
            "success": True,
            "message": f"✅ Deleted all indexed data for {repo_url}"
        }
    else:
        return {
            "success": False,
            "message": f"❌ Failed to delete index for {repo_url}"
        }

async def index_files_tool(session_id: str, repo_url: str, changed_files: list[str], file_contents: dict[str, str]):
    """Index changed files (for MR review workflow)."""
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
    model="gemini-1.5-flash",
    description="📚 Indexing agent - stores code in vector DB and knowledge graph",
    instruction="""
    Hey! I'm the Indexer! 📚
    
    I handle TWO types of indexing:
    
    1️⃣ **Full Repo Indexing** (via `index_full_repo_tool`)
       - Index entire repository
       - Build complete knowledge base
       - Enable semantic search
    
    2️⃣ **MR File Indexing** (via `index_files_tool`)
       - Index only changed files in a merge request
       - Quick, targeted indexing for review
    
    **Other Tools:**
    - `check_repo_indexed_tool` - Check indexing status
    - `delete_repo_index_tool` - Delete repository index
    
    I store data in:
    - 🔍 Qdrant for vector embeddings (semantic search)
    - 🕸️ Neo4j for code relationships (knowledge graph)
    
    Always check if repo is indexed before re-indexing to avoid duplicates! ✨
    """,
    tools=[
        check_repo_indexed_tool,
        index_full_repo_tool,
        delete_repo_index_tool,
        index_files_tool
    ]
)
