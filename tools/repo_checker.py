# tools/repo_checker.py
import logging
from typing import Optional, Dict, Any
from tools.qdrant_tool import QdrantTool

logger = logging.getLogger(__name__)

class RepoChecker:
    """Check repository indexing status in Qdrant."""
    
    def __init__(self):
        self.qdrant = QdrantTool()
    
    def is_repo_indexed(self, repo_url: str) -> bool:
        """Check if a repository is already indexed in Qdrant."""
        if not self.qdrant.client:
            return False
        
        try:
            # Search for any points with this repo URL
            results = self.qdrant.client.scroll(
                collection_name="code_chunks",
                scroll_filter={
                    "must": [
                        {
                            "key": "repo",
                            "match": {
                                "value": repo_url
                            }
                        }
                    ]
                },
                limit=1
            )
            
            points, _ = results
            return len(points) > 0
            
        except Exception as e:
            logger.error(f"Error checking repo index: {e}")
            return False
    
    def get_repo_stats(self, repo_url: str) -> Optional[Dict[str, Any]]:
        """Get statistics about indexed repository."""
        if not self.qdrant.client:
            return None
        
        try:
            # Count points for this repo
            results = self.qdrant.client.scroll(
                collection_name="code_chunks",
                scroll_filter={
                    "must": [
                        {
                            "key": "repo",
                            "match": {
                                "value": repo_url
                            }
                        }
                    ]
                },
                limit=1000
            )
            
            points, _ = results
            
            if not points:
                return None
            
            # Extract unique file paths
            files = set()
            for point in points:
                if point.payload and "path" in point.payload:
                    files.add(point.payload["path"])
            
            return {
                "repo_url": repo_url,
                "total_chunks": len(points),
                "unique_files": len(files),
                "indexed": True
            }
            
        except Exception as e:
            logger.error(f"Error getting repo stats: {e}")
            return None
    
    def delete_repo_index(self, repo_url: str) -> bool:
        """Delete all indexed data for a repository."""
        if not self.qdrant.client:
            return False
        
        try:
            # Delete all points matching this repo
            self.qdrant.client.delete(
                collection_name="code_chunks",
                points_selector={
                    "filter": {
                        "must": [
                            {
                                "key": "repo",
                                "match": {
                                    "value": repo_url
                                }
                            }
                        ]
                    }
                }
            )
            
            logger.info(f"✅ Deleted index for repo: {repo_url}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting repo index: {e}")
            return False
