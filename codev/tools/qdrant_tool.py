# tools/qdrant_tool.py
import os, logging
from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams

logger = logging.getLogger("qdrant_tool")
logger.setLevel(os.getenv("CODEV_LOG_LEVEL", "INFO"))

class QdrantTool:
    def __init__(self):
        url = os.getenv("QDRANT_URL")
        api_key = os.getenv("QDRANT_API_KEY")
        if not url or not api_key:
            logger.warning("Qdrant not configured — operations will be no-ops.")
            self.client = None
            return
        self.client = QdrantClient(url=url, api_key=api_key)
        self._ensure()

    def _ensure(self):
        dim = int(os.getenv("CODEV_VECTOR_DIM", "384"))
        try:
            self.client.get_collection("code_chunks")
        except Exception:
            self.client.recreate_collection(collection_name="code_chunks", vectors_config=VectorParams(size=dim, distance="Cosine"))
        try:
            self.client.get_collection("memories")
        except Exception:
            self.client.recreate_collection(collection_name="memories", vectors_config=VectorParams(size=dim, distance="Cosine"))

    def upsert(self, repo: str, path: str, vector: list, payload: dict = None):
        if not self.client:
            logger.debug("Qdrant stub upsert %s %s", repo, path)
            return
        # Generate a valid integer ID from repo + path
        id_str = f"{repo}:{path}"
        id_int = abs(hash(id_str)) % (2**63 - 1)  # Ensure positive 63-bit integer
        self.client.upsert(collection_name="code_chunks", points=[{"id": id_int, "vector": vector, "payload": payload or {"repo": repo, "path": path}}])

    def search_similar(self, vector, top_k: int = 5):
        if not self.client:
            return []
        hits = self.client.search(collection_name="code_chunks", query_vector=vector, limit=top_k, with_payload=True)
        return hits
