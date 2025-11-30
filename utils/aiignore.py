# utils/aiignore.py
import os
import pathspec

def is_ignored(path: str, ignore_file: str = ".aiignore") -> bool:
    if not os.path.exists(ignore_file):
        return False
    with open(ignore_file, "r") as fh:
        lines = [l.rstrip() for l in fh if l.strip() and not l.strip().startswith("#")]
    spec = pathspec.PathSpec.from_lines("gitwildmatch", lines)
    return spec.match_file(path)
