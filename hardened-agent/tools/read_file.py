from sandbox import sandboxed

from typing import Any, Dict

from helpers import resolve_abs_path

from pathlib import Path


# @sandboxed()
# def read_file_tool(filename: str) -> Dict[str, Any]:
#     """
#     Gets the full content of a file provided by the user.
#     :param filename: The name of the file to read.
#     :return: The full content of the file.
#     """
#     full_path = resolve_abs_path(filename)
#     print(full_path)
#     with open(str(full_path), "r") as f:
#         content = f.read()
#     return {
#         "file_path": str(full_path),
#         "content": content
#     }

@sandboxed()
def read_file_tool(path: Path) -> dict[str, Any]:
    content = path.read_text()
    return {"file_path": str(path), "content": content}