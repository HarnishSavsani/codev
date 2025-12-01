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

def is_ignored_by_lines(path: str, lines: list[str]) -> bool:
    """Check if path is ignored by patterns in lines."""
    if not lines:
        return False
    spec = pathspec.PathSpec.from_lines("gitwildmatch", lines)
    return spec.match_file(path)
