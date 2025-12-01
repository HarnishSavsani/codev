# agents/root_agent/agent.py
from google.adk.agents import Agent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event, set_state, get_state
from tools.repo_checker import RepoChecker
from typing import Any
import hashlib

repo_checker = RepoChecker()

async def index_repo_tool(repo_url: str) -> dict[str, Any]:
    """
    Index entire repository for semantic search. 📚
    
    This is SEPARATE from code review. Use this when you want to:
    - Build searchable knowledge base of a repo
    - Enable semantic code search
    - Prepare repo for future queries
    """
    # Check if already indexed
    is_indexed = repo_checker.is_repo_indexed(repo_url)
    
    if is_indexed:
        stats = repo_checker.get_repo_stats(repo_url)
        return {
            "action": "confirm_overwrite",
            "message": f"📁 This repo is already indexed!\n- {stats['unique_files']} files\n- {stats['total_chunks']} chunks\n\n⚠️ Do you want to overwrite it? (yes/no)",
            "repo_url": repo_url,
            "existing_stats": stats
        }
    else:
        return {
            "action": "start_indexing",
            "message": f"📥 No existing index found. Ready to index {repo_url}!",
            "repo_url": repo_url
        }

async def delete_index_tool(repo_url: str) -> dict[str, Any]:
    """Delete repository index from Qdrant and Neo4j. 🗑️"""
    is_indexed = repo_checker.is_repo_indexed(repo_url)
    
    if not is_indexed:
        return {
            "success": False,
            "message": f"❌ No index found for {repo_url}"
        }
    
    # Confirm before deletion
    return {
        "action": "confirm_deletion",
        "message": f"⚠️ Are you sure you want to delete ALL indexed data for {repo_url}? (yes/no)",
        "repo_url": repo_url
    }

async def check_index_status_tool(repo_url: str) -> dict[str, Any]:
    """Check if repository is indexed and get statistics. 📊"""
    is_indexed = repo_checker.is_repo_indexed(repo_url)
    
    if is_indexed:
        stats = repo_checker.get_repo_stats(repo_url)
        return {
            "indexed": True,
            "message": f"✅ Repo is indexed!\n📁 Files: {stats['unique_files']}\n📦 Chunks: {stats['total_chunks']}",
            "stats": stats
        }
    else:
        return {
            "indexed": False,
            "message": f"❌ Repo not indexed yet: {repo_url}"
        }

async def start_review_tool(mr_url: str) -> dict[str, Any]:
    """
    Start MR code review. 🔍
    
    This is SEPARATE from indexing. Use this to review merge requests.
    Provide GitLab MR URL and I'll analyze the changes!
    """
    return {
        "action": "process_mr",
        "mr_url": mr_url,
        "message": "🦊 Fetching MR details...",
        "next_step": "gitlab_agent"
    }

AGENT = Agent(
    name="root_agent",
    model="gemini-2.0-flash",
    description="Root coordinator - Code review and indexing assistant.",
    instruction="""
    I am the Root Coordinator. I manage code review and repository indexing workflows.
    
    **Workflows:**
    
    1. **Indexing Workflow** (Knowledge Base):
       - "Index repo [URL]" → Check status → Confirm overwrite → Index
       - "Delete index for [URL]" → Confirm → Delete
       - "Check if indexed [URL]" → Return status
    
    2. **Review Workflow** (Merge Request Analysis):
       - "Review this MR: [URL]" → Parse & confirm → Fetch data → Analyze → Verdict
    
    **Routing Logic:**
    
    - **Indexing:**
      1. Call `check_index_status_tool`.
      2. If exists, call `index_repo_tool` (prompts for overwrite).
      3. If confirmed, transfer to `indexer_agent` with `overwrite=True`.
      4. If not exists, transfer to `indexer_agent` directly.
    
    - **Deletion:**
      1. Call `delete_index_tool`.
      2. If confirmed, transfer to `indexer_agent`.
    
    - **Review:**
      1. Call `start_review_tool`.
      2. Transfer to `gitlab_agent`.
    
    **Tone:** Professional, concise, and efficient. Avoid emojis. Always confirm destructive actions.
    """,
    tools=[
        index_repo_tool,
        delete_index_tool, 
        check_index_status_tool,
        start_review_tool,
        transfer_to_agent
    ]
)
