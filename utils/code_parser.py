import ast
import re
import logging

logger = logging.getLogger("code_parser")

class CodeParser:
    """Parses code files to extract metadata like imports, classes, and functions."""

    def parse_file(self, content: str, filename: str) -> dict:
        """
        Parse file content based on extension.
        Returns a dict with 'imports', 'classes', 'functions'.
        """
        if filename.endswith(".py"):
            return self._parse_python(content)
        elif filename.endswith((".js", ".ts", ".jsx", ".tsx", ".java", ".c", ".cpp", ".h")):
            return self._parse_generic(content)
        else:
            return {"imports": [], "classes": [], "functions": []}

    def _parse_python(self, content: str) -> dict:
        imports = []
        classes = []
        functions = []
        
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.append(node.module)
                elif isinstance(node, ast.ClassDef):
                    classes.append(node.name)
                elif isinstance(node, ast.FunctionDef):
                    functions.append(node.name)
        except Exception as e:
            logger.warning(f"Failed to parse Python content: {e}")
            
        return {
            "imports": list(set(imports)),
            "classes": classes,
            "functions": functions
        }

    def _parse_generic(self, content: str) -> dict:
        """Regex-based parsing for other languages."""
        imports = []
        
        # Common import patterns
        # import x from 'y'; (JS/TS)
        # import 'y'; (Dart)
        # #include <y> (C/C++)
        # import y; (Java)
        
        import_patterns = [
            r'import\s+[\w\s{},*]+\s+from\s+[\'"](.+?)[\'"]', # JS/TS
            r'import\s+[\'"](.+?)[\'"]', # Simple import
            r'#include\s+[<"](.+?)[>"]', # C/C++
            r'import\s+([\w.]+);' # Java
        ]
        
        for pattern in import_patterns:
            matches = re.findall(pattern, content)
            imports.extend(matches)
            
        return {
            "imports": list(set(imports)),
            "classes": [], # Hard to do reliably with regex
            "functions": []
        }
