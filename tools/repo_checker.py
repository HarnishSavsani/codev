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
            # Scroll through all points and check payloads
            # This is less efficient but works without requiring keyword index
            results = self.qdrant.client.scroll(
                collection_name="code_chunks",
                limit=100,
                with_payload=True
            )
            
            points, _ = results
            
            # Check if any point has matching repo URL
            for point in points:
                if point.payload and point.payload.get("repo") == repo_url:
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking repo index: {e}")
            return False
    
    def get_repo_stats(self, repo_url: str) -> Optional[Dict[str, Any]]:
        """Get statistics about indexed repository."""
        if not self.qdrant.client:
            return None
        
        try:
            # Scroll through all points and filter by repo
            results = self.qdrant.client.scroll(
                collection_name="code_chunks",
                limit=1000,
                with_payload=True
            )
            
            points, _ = results
            
            # Filter for this repo
            repo_points = [p for p in points if p.payload and p.payload.get("repo") == repo_url]
            
            if not repo_points:
                return None
            
            # Extract unique file paths
            files = set()
            for point in repo_points:
                if point.payload and "path" in point.payload:
                    files.add(point.payload["path"])
            
            return {
                "repo_url": repo_url,
                "total_chunks": len(repo_points),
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
