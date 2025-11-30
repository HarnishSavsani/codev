import os

class QdrantTool:
    def __init__(self):
        self.url = os.getenv("QDRANT_URL")
        self.api_key = os.getenv("QDRANT_API_KEY")

    def store(self, repo, path, vector):
        # Stub implementation
        if not self.url or not self.api_key:
            print("Qdrant credentials missing")
            return
        print(f"Stored vector for {path} in {repo} at {self.url}")
