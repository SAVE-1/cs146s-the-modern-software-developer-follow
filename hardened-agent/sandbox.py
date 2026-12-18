from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Concatenate

# What a tool looks like before sandboxing: takes a resolved Path first
type PathTool[**P, R] = Callable[Concatenate[Path, P], R]
# What it looks like after: takes a raw str/Path, may return an error string
type SandboxedTool[**P, R] = Callable[Concatenate[str | Path, P], R | str]

class OutsideRootError(ValueError):
    """Raised when a path escapes the allowed root directory."""

def resolve_within(root: Path, path: str | Path) -> Path:
    """Return the resolved path, or raise OutsideRootError if it escapes root."""
    root = root.resolve()
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        raise OutsideRootError(f"{path!r} is outside {root}")
    return resolved

def sandboxed[**P, R](
    root: Path | None = None,
) -> Callable[[PathTool[P, R]], SandboxedTool[P, R]]:
    """Sandboxes agent operations to root folder (default: cwd).
    Additional sandboxing is required for anything beyond folder level."""
    resolved_root = (root or Path.cwd()).resolve()

    def decorator(func: PathTool[P, R]) -> SandboxedTool[P, R]:
        @wraps(func)
        def wrapper(path: str | Path, *args: P.args, **kwargs: P.kwargs) -> R | str:
            try:
                resolved = resolve_within(resolved_root, path)
            except OutsideRootError as e:
                return f"Error: {e}"
            return func(resolved, *args, **kwargs)
        return wrapper
    return decorator
