# tools/gitlab_tool.py
import os
import re
import logging
from typing import Optional, Dict, List, Any
import gitlab
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class GitLabTool:
    """GitLab API wrapper for MR and repository operations."""
    
    def __init__(self):
        self.gitlab_url = os.getenv("GITLAB_URL", "https://gitlab.com")
        self.gitlab_token = os.getenv("GITLAB_TOKEN")
        
        if not self.gitlab_token:
            logger.warning("No GITLAB_TOKEN found. Attempting anonymous access (public repos only).")
            try:
                self.client = gitlab.Gitlab(self.gitlab_url)
            except Exception as e:
                logger.error(f"Failed to initialize anonymous GitLab client: {e}")
                self.client = None
        else:
            try:
                self.client = gitlab.Gitlab(self.gitlab_url, private_token=self.gitlab_token)
                self.client.auth()
                logger.info(f"✅ Connected to GitLab at {self.gitlab_url}")
            except Exception as e:
                logger.error(f"Failed to connect to GitLab: {e}")
                self.client = None
    
    def parse_repo_url(self, url: str) -> Optional[str]:
        """
        Parse GitLab repository URL to extract project path.
        
        Examples:
        - https://gitlab.com/group/project
        - https://gitlab.com/group/subgroup/project
        
        Returns: "group/project"
        """
        if not url:
            return None
            
        # Remove protocol and domain
        parts = url.split("gitlab.com/")
        if len(parts) > 1:
            return parts[1].strip("/")
        return None

    def parse_mr_url(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Parse GitLab MR URL to extract project and MR information.
        
        Examples:
        - https://gitlab.com/group/project/-/merge_requests/123
        - https://gitlab.com/group/subgroup/project/-/merge_requests/456
        
        Returns:
        {
            "project_path": "group/project",
            "mr_iid": 123,
            "gitlab_url": "https://gitlab.com"
        }
        """
        if not url:
            return None
        
        # Parse URL pattern: https://gitlab.com/group/project/-/merge_requests/123
        pattern = r'https?://([^/]+)/(.+?)/-/merge_requests/(\d+)'
        match = re.match(pattern, url)
        
        if not match:
            # Don't log error here, let caller handle it if it's not an MR URL
            return None
        
        host, project_path, mr_iid = match.groups()
        gitlab_url = f"https://{host}"
        
        return {
            "project_path": project_path,
            "mr_iid": int(mr_iid),
            "gitlab_url": gitlab_url,
            "original_url": url
        }
    
    def fetch_mr_details(self, project_path: str, mr_iid: int) -> Optional[Dict[str, Any]]:
        """Fetch MR metadata from GitLab."""
        if not self.client:
            logger.error("GitLab client not initialized")
            return None
        
        try:
            project = self.client.projects.get(project_path)
            mr = project.mergerequests.get(mr_iid)
            
            return {
                "title": mr.title,
                "description": mr.description,
                "state": mr.state,
                "source_branch": mr.source_branch,
                "target_branch": mr.target_branch,
                "author": mr.author.get("name", "Unknown"),
                "web_url": mr.web_url,
                "project_id": project.id,
                "project_name": project.name,
                "repo_url": project.http_url_to_repo
            }
        except Exception as e:
            logger.error(f"Failed to fetch MR details: {e}")
            return None
    
    def get_mr_diff(self, project_path: str, mr_iid: int) -> Optional[Dict[str, Any]]:
        """Get changed files and diffs from MR."""
        if not self.client:
            logger.error("GitLab client not initialized")
            return None
        
        try:
            project = self.client.projects.get(project_path)
            mr = project.mergerequests.get(mr_iid)
            changes = mr.changes()
            
            changed_files = []
            file_diffs = {}
            
            for change in changes.get("changes", []):
                file_path = change.get("new_path") or change.get("old_path")
                if file_path:
                    changed_files.append(file_path)
                    file_diffs[file_path] = {
                        "old_path": change.get("old_path"),
                        "new_path": change.get("new_path"),
                        "diff": change.get("diff", ""),
                        "new_file": change.get("new_file", False),
                        "deleted_file": change.get("deleted_file", False),
                        "renamed_file": change.get("renamed_file", False)
                    }
            
            return {
                "changed_files": changed_files,
                "file_diffs": file_diffs,
                "total_changes": len(changed_files)
            }
        except Exception as e:
            logger.error(f"Failed to get MR diff: {e}")
            return None
    
    def fetch_file_contents(self, project_path: str, ref: str, file_paths: List[str]) -> Dict[str, str]:
        """Fetch file contents from repository at given ref."""
        if not self.client:
            logger.error("GitLab client not initialized")
            return {}
        
        file_contents = {}
        
        try:
            project = self.client.projects.get(project_path)
            
            for file_path in file_paths:
                try:
                    file_obj = project.files.get(file_path=file_path, ref=ref)
                    content = file_obj.decode().decode('utf-8')
                    file_contents[file_path] = content
                except Exception as e:
                    logger.warning(f"Could not fetch {file_path}: {e}")
                    file_contents[file_path] = ""
            
            return file_contents
        except Exception as e:
            logger.error(f"Failed to fetch file contents: {e}")
            return {}
    
    def get_full_mr_data(self, mr_url: str) -> Optional[Dict[str, Any]]:
        """
        Complete MR processing: parse URL, get details, diff, and file contents.
        This is the main method to use for code review workflow.
        """
        # Parse URL
        parsed = self.parse_mr_url(mr_url)
        if not parsed:
            return None
        
        project_path = parsed["project_path"]
        mr_iid = parsed["mr_iid"]
        
        # Get MR details
        details = self.fetch_mr_details(project_path, mr_iid)
        if not details:
            return None
        
        # Get diff
        diff_data = self.get_mr_diff(project_path, mr_iid)
        if not diff_data:
            return None
        
        # Get file contents
        file_contents = self.fetch_file_contents(
            project_path,
            details["source_branch"],
            diff_data["changed_files"]
        )
        
        return {
            "mr_url": mr_url,
            "project_path": project_path,
            "mr_iid": mr_iid,
            "repo_url": details["repo_url"],
            "title": details["title"],
            "description": details["description"],
            "source_branch": details["source_branch"],
            "target_branch": details["target_branch"],
            "author": details["author"],
            "changed_files": diff_data["changed_files"],
            "file_contents": file_contents,
            "file_diffs": diff_data["file_diffs"]
        }

    def list_repo_files(self, project_path: str, ref: str = None) -> List[str]:
        """List all files in the repository recursively."""
        if not self.client:
            logger.error("GitLab client not initialized")
            return []
        
        try:
            project = self.client.projects.get(project_path)
            if not ref:
                ref = project.default_branch
                
            # recursive=True gets all files in the tree
            items = project.repository_tree(ref=ref, recursive=True, all=True)
            # Filter only blobs (files), ignore directories (trees)
            files = [item['path'] for item in items if item['type'] == 'blob']
            return files
        except Exception as e:
            logger.error(f"Failed to list repo files: {e}")
            return []

    def get_file_content(self, project_path: str, file_path: str, ref: str = None) -> str:
        """Fetch content of a single file."""
        if not self.client:
            logger.error("GitLab client not initialized")
            return ""
        
        try:
            project = self.client.projects.get(project_path)
            if not ref:
                ref = project.default_branch
                
            file_obj = project.files.get(file_path=file_path, ref=ref)
            return file_obj.decode().decode('utf-8')
        except Exception as e:
            logger.warning(f"Could not fetch {file_path}: {e}")
            return ""
