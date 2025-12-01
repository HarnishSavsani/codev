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
    
    # Parse repo URL to get project path
    project_path = gitlab_tool.parse_repo_url(repo_url)
    
    if not project_path:
        # Try MR URL parser as fallback if user provided MR URL for indexing (unlikely but possible)
        parsed = gitlab_tool.parse_mr_url(repo_url)
        if parsed:
            project_path = parsed["project_path"]
    
    if not project_path:
        return {
            "success": False,
            "message": "❌ Invalid GitLab URL. Could not extract project path."
        }

    await emit_event({"event": "indexing_started", "repo": repo_url, "message": "🔍 Fetching file list..."})

    # 1. List all files
    all_files = gitlab_tool.list_repo_files(project_path)
    if not all_files:
        return {
            "success": False,
            "message": "❌ Failed to list files or repo is empty."
        }

    # 2. Fetch .aiignore if exists
    ignore_patterns = []
    if ".aiignore" in all_files:
        content = gitlab_tool.get_file_content(project_path, ".aiignore")
        if content:
            ignore_patterns = [line.strip() for line in content.splitlines() if line.strip() and not line.strip().startswith("#")]

    # 3. Filter and Index
    indexed_count = 0
    total_files = len(all_files)
    
    from utils.aiignore import is_ignored_by_lines
    from utils.code_parser import CodeParser
    
    parser = CodeParser()

    for i, f in enumerate(all_files):
        # Skip ignored files
        if is_ignored_by_lines(f, ignore_patterns):
            continue
            
        # Skip non-text files (heuristic)
        if f.endswith(('.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.tar', '.gz', '.pyc', '.class')):
            continue

        # Fetch content
        content = gitlab_tool.get_file_content(project_path, f)
        if not content:
            continue
            
        # Parse code for relationships
        parsed_data = parser.parse_file(content, f)

        # Create embedding
        try:
            vec = EMBED.encode(content).tolist()
            
            # Store in Qdrant
            qdrant.upsert(repo_url, f, vec)
            
            # Store in Neo4j with relationships
            neo4j.upsert_file(
                repo_url, 
                f, 
                meta={"indexed": True},
                imports=parsed_data["imports"],
                classes=parsed_data["classes"],
                functions=parsed_data["functions"]
            )
            
            indexed_count += 1
            
            # Emit progress every 10 files
            if indexed_count % 10 == 0:
                await emit_event({"event": "indexing_progress", "indexed": indexed_count, "total": total_files})
                
        except Exception as e:
            print(f"Failed to index {f}: {e}")
            continue

    await emit_event({"event": "indexing_complete", "repo": repo_url, "count": indexed_count})

    return {
        "success": True,
        "message": f"✅ Successfully indexed {indexed_count} files from {repo_url}",
        "repo_url": repo_url,
        "stats": {"indexed_files": indexed_count, "total_scanned": total_files}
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
    model="gemini-2.0-flash",
    description="Indexing agent - stores code in vector DB and knowledge graph",
    instruction="""
    I am the Indexer. I handle repository indexing and knowledge base management.
    
    **Capabilities:**
    
    1. **Full Repo Indexing** (`index_full_repo_tool`):
       - Indexes the entire repository.
       - Builds the knowledge base for semantic search.
    
    2. **MR File Indexing** (`index_files_tool`):
       - Indexes only changed files in a merge request.
    
    **Tools:**
    - `check_repo_indexed_tool`: Check status.
    - `delete_repo_index_tool`: Delete index.
    
    **Storage:**
    - Qdrant: Vector embeddings.
    - Neo4j: Knowledge graph.
    
    **Protocol:** Always check if a repo is indexed before re-indexing to prevent duplicates.
    """,
    tools=[
        check_repo_indexed_tool,
        index_full_repo_tool,
        delete_repo_index_tool,
        index_files_tool
    ]
)
