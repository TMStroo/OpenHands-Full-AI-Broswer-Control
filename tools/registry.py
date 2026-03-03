import inspect
import json
from typing import Callable, Any

_tools: dict[str, dict] = {}


def tool(name: str, description: str, parameters: dict | None = None):
    def decorator(func: Callable) -> Callable:
        _tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters or {"type": "object", "properties": {}},
            "function": func,
            "is_async": inspect.iscoroutinefunction(func),
        }
        return func
    return decorator


def get_all_tools() -> dict[str, dict]:
    return _tools


def get_tool(name: str) -> dict | None:
    return _tools.get(name)


def get_ollama_tool_definitions() -> list[dict]:
    definitions = []
    for name, tool_info in _tools.items():
        definitions.append({
            "type": "function",
            "function": {
                "name": tool_info["name"],
                "description": tool_info["description"],
                "parameters": tool_info["parameters"],
            }
        })
    return definitions


async def execute_tool(name: str, arguments: dict) -> str:
    tool_info = _tools.get(name)
    if not tool_info:
        return f"❌ Unknown tool: {name}"

    try:
        func = tool_info["function"]
        if tool_info["is_async"]:
            result = await func(**arguments)
        else:
            result = func(**arguments)

        if not isinstance(result, str):
            result = json.dumps(result, indent=2, default=str)

        if len(result) > 4000:
            result = result[:4000] + "\n... (truncated)"

        return result

    except TypeError as e:
        return f"❌ Tool '{name}' argument error: {str(e)}"
    except Exception as e:
        return f"❌ Tool '{name}' failed: {type(e).__name__}: {str(e)}"
