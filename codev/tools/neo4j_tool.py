# tools/neo4j_tool.py
import os, logging
from neo4j import GraphDatabase

logger = logging.getLogger("neo4j_tool")
logger.setLevel(os.getenv("CODEV_LOG_LEVEL", "INFO"))

class Neo4jTool:
    def __init__(self):
        uri = os.getenv("NEO4J_URI")
        user = os.getenv("NEO4J_USERNAME")
        pwd = os.getenv("NEO4J_PASSWORD")
        if not uri or not user or not pwd:
            logger.warning("Neo4j not configured — KG operations are stubs.")
            self.driver = None
            return
        self.driver = GraphDatabase.driver(uri, auth=(user, pwd))

    def upsert_file(self, repo: str, path: str, meta: dict = None):
        if not self.driver:
            logger.debug("Neo4j stub upsert %s %s", repo, path)
            return
        with self.driver.session() as s:
            s.run("MERGE (f:File {repo:$repo, path:$path}) SET f += $meta", repo=repo, path=path, meta=meta or {})

    def query_imports(self, repo: str):
        if not self.driver:
            return []
        with self.driver.session() as s:
            res = s.run("MATCH (f:File {repo:$repo})-[r:IMPORTS]->(g:File) RETURN f.path as from, collect(g.path) as imports", repo=repo)
            return [r.data() for r in res]
