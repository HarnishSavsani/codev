# agents/gitlab_agent/agent.py
from google.adk.agents import Agent
from tools.gitlab_tool import GitLabTool
from typing import Any
import logging

logger = logging.getLogger(__name__)
gitlab = GitLabTool()

async def process_mr_url_tool(mr_url: str) -> dict[str, Any]:
    """
    Process GitLab MR URL and fetch all necessary data for code review.
    
    This tool handles:
    - URL parsing and validation
    - Fetching MR metadata
    - Getting changed files and diffs
    - Retrieving file contents
    
    Returns complete MR data ready for review pipeline.
    """
    logger.info(f"🔍 Processing MR URL: {mr_url}")
    
    # Get complete MR data
    mr_data = gitlab.get_full_mr_data(mr_url)
    
    if not mr_data:
        return {
            "success": False,
            "error": "Failed to fetch MR data. Please check the URL and your GitLab token."
        }
    
    logger.info(f"✅ Successfully fetched MR data: {mr_data['title']}")
    logger.info(f"📁 Changed files: {len(mr_data['changed_files'])}")
    
    return {
        "success": True,
        "data": mr_data
    }

async def parse_mr_url_tool(mr_url: str) -> dict[str, Any]:
    """Parse GitLab MR URL to extract project and MR information."""
    parsed = gitlab.parse_mr_url(mr_url)
    
    if not parsed:
        return {
            "success": False,
            "error": "Invalid GitLab MR URL format"
        }
    
    return {
        "success": True,
        "data": parsed
    }

AGENT = Agent(
    name="gitlab_agent",
    model="gemini-1.5-flash",
    description="🦊 GitLab integration agent - handles MR URL processing, data fetching, and repository operations",
    instruction="""
    Hey! I'm your GitLab assistant! 🦊
    
    I can help you with:
    ✨ Processing GitLab MR URLs
    📥 Fetching merge request details
    📁 Getting changed files and diffs
    💾 Retrieving file contents
    
    When you receive a GitLab MR URL, use `process_mr_url_tool` to get all the data needed for code review.
    I'll handle all the GitLab API interactions and provide clean, structured data! 🚀
    """,
    tools=[process_mr_url_tool, parse_mr_url_tool]
)
