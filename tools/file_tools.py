import os
import shutil
from tools.registry import tool

@tool(
    name="read_file",
    description="Read the contents of a file.",
    parameters={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Path to the file"}
        },
        "required": ["path"]
    }
)
def read_file(path: str) -> str:
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        return f"❌ File not found: {path}"
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"❌ Error reading file: {str(e)}"

@tool(
    name="write_file",
    description="Write content to a file. Overwrites if it exists.",
    parameters={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Path to the file"},
            "content": {"type": "string", "description": "Content to write"}
        },
        "required": ["path", "content"]
    }
)
def write_file(path: str, content: str) -> str:
    path = os.path.expanduser(path)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"✅ Written to: {path}"
    except Exception as e:
        return f"❌ Error writing file: {str(e)}"

@tool(
    name="search_files",
    description="Search for a string within files in a directory.",
    parameters={
        "type": "object",
        "properties": {
            "directory": {"type": "string", "description": "Directory to search in"},
            "query": {"type": "string", "description": "String to search for"}
        },
        "required": ["directory", "query"]
    }
)
def search_files(directory: str, query: str) -> str:
    directory = os.path.expanduser(directory)
    matches = []
    try:
        for root, _, files in os.walk(directory):
            for file in files:
                if file.endswith(('.py', '.txt', '.md', '.html', '.css', '.js')):
                    full_path = os.path.join(root, file)
                    try:
                        with open(full_path, 'r', encoding='utf-8') as f:
                            if query.lower() in f.read().lower():
                                matches.append(full_path)
                    except:
                        pass
        if not matches:
            return "🔍 No matches found."
        return "🔍 Matches found in:\n" + "\n".join(matches[:10])
    except Exception as e:
        return f"❌ Search failed: {str(e)}"
