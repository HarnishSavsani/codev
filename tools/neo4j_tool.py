# tools/neo4j_tool.py
import os, logging
from neo4j import GraphDatabase
from typing import Dict, List, Any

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

    def upsert_file(self, repo_url: str, file_path: str, meta: Dict[str, Any] = None, 
                   imports: List[str] = None, classes: List[str] = None, functions: List[str] = None):
        """
        Upsert a file node and its relationships.
        """
        if not self.driver:
            return
            
        meta = meta or {}
        imports = imports or []
        classes = classes or []
        functions = functions or []
        
        query = """
        MERGE (f:File {repo: $repo, path: $path})
        SET f += $meta, f.updated_at = datetime()
        
        // Clear old relationships
        WITH f
        OPTIONAL MATCH (f)-[r:IMPORTS]->() DELETE r
        WITH f
        OPTIONAL MATCH (f)-[r:DEFINES]->() DELETE r
        
        // Create Import relationships
        WITH f
        UNWIND $imports as imp
        MERGE (m:Module {name: imp})
        MERGE (f)-[:IMPORTS]->(m)
        
        // Create Class definitions
        WITH f
        UNWIND $classes as cls
        MERGE (c:Class {name: cls, repo: $repo})
        MERGE (f)-[:DEFINES]->(c)
        
        // Create Function definitions
        WITH f
        UNWIND $functions as func
        MERGE (fn:Function {name: func, repo: $repo})
        MERGE (f)-[:DEFINES]->(fn)
        """
        
        try:
            with self.driver.session() as session:
                session.run(query, {
                    "repo": repo_url, 
                    "path": file_path, 
                    "meta": meta,
                    "imports": imports,
                    "classes": classes,
                    "functions": functions
                })
        except Exception as e:
            logger.error(f"Failed to upsert file {file_path}: {e}")

    def query_imports(self, repo: str):
        if not self.driver:
            return []
        with self.driver.session() as s:
            res = s.run("MATCH (f:File {repo:$repo})-[r:IMPORTS]->(g:File) RETURN f.path as from, collect(g.path) as imports", repo=repo)
            return [r.data() for r in res]
