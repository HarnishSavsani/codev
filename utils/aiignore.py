import os, pathspec

def is_ignored(path, ignore_file=".aiignore"):
    if not os.path.exists(ignore_file):
        return False
    with open(ignore_file) as f:
        spec = pathspec.PathSpec.from_lines("gitwildmatch", f)
    return spec.match_file(path)
