import inspect
import re
import subprocess
import os

# from litellm import completion

from ollama import chat
from ollama import ChatResponse

from dotenv import load_dotenv

import inspect

from tools.read_file import read_file_tool
from tools.list_files import list_files_tool
from tools.edit_file import edit_file_tool

load_dotenv()

SYSTEM_PROMPT = """
You are a coding assistant whose goal it is to help us solve coding tasks. 
You have access to a series of tools you can execute. Here are the tools you can execute:

{tool_list_repr}

When you want to use a tool, reply with exactly one line in the format: 'tool: TOOL_NAME({{JSON_ARGS}})' and nothing else.
The JSON must be a single object with named keys matching the parameter names, never positional arguments.

Examples:
tool: list_files({{"path": "."}})
tool: read_file({{"filename": "main.py"}})
tool: edit_file({{"path": "hello.py", "old_str": "", "new_str": "print(\\"hello world\\")\\n"}})

You can only edit or read files in the current working directory, and it's children.
"""

# https://docs.ollama.com/capabilities/tool-calling#python

def query_lm(messages) -> str | None:
    response: ChatResponse = chat(
        model='qwen3:8b',
        messages=messages,
        think=False,                    # skip the reasoning tokens
        options={'num_ctx': 8192},      # default 4096 is tight with tool schemas
    )
    return response.message.content

def parse_action(lm_output: str) -> str:
    """Take LM output, return action"""
    matches = re.findall(
        r"```bash-action\s*\n(.*?)\n```", 
        lm_output, 
        re.DOTALL
    )
    return matches[0].strip() if matches else ""

def execute_action(command: str) -> str:
    """Execute action, return output"""
    result = subprocess.run(
        command,
        shell=True,
        text=True,
        env=os.environ,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=30,
    )
    return result.stdout

TOOL_REGISTRY = {
    "read_file": read_file_tool,
    "list_files": list_files_tool,
    "edit_file": edit_file_tool 
}

def get_tool_str_representation(tool_name: str) -> str:
    tool = TOOL_REGISTRY[tool_name]
    return f"""
Name: {tool_name}
Description: {tool.__doc__}
Signature: {inspect.signature(tool)}
    """

def get_full_system_prompt() -> str:
    tool_str_repr = ""
    for tool_name in TOOL_REGISTRY:
        tool_str_repr += "TOOL\n===" + get_tool_str_representation(tool_name)
        tool_str_repr += f"\n{"="*15}\n"
    return SYSTEM_PROMPT.format(tool_list_repr=tool_str_repr)

# Main agent loop
messages = [{
    "role": "system", 
    "content": "You are a helpful assistant. When you want to run a command, wrap it in ```bash-action\n<command>\n```. To finish, run the exit command."
}, {
    "role": "user", 
    "content": "List the files in the current directory"
}]

def run_coding_agent_loop() -> None:
    print("loop :)")
    print("Hardened agent, with native Ollama calls")
    print(get_full_system_prompt())


if __name__ == "__main__":
    run_coding_agent_loop()
