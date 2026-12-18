from pathlib import Path

def resolve_abs_path(path_str: str) -> Path:
    """
    Resolves absolute path of the file.

    ie. file.py -> /Users/home/mihail/modern-software-dev-lectures/file.py
    """
    path = Path(path_str).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    return path
