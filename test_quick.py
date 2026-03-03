import sys
sys.path.insert(0, ".")

import config
import tools.browser_tools
import tools.system_tools
import tools.file_tools
from tools.registry import get_ollama_tool_definitions

tools_list = get_ollama_tool_definitions()
print(f"Registered {len(tools_list)} tools:")
for t in tools_list:
    name = t["function"]["name"]
    desc = t["function"]["description"][:60]
    print(f"  {name}: {desc}")

from agent.llm import OllamaClient
client = OllamaClient()
ok = client.is_available()
print(f"\nOllama: {'connected' if ok else 'NOT connected'}")
print(f"Model: {config.OLLAMA_MODEL}")

print("\nAll imports successful!")
