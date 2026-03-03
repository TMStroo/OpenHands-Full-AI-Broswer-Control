import asyncio
import json
from rich.console import Console

import config
from agent.llm import OllamaClient
from agent.memory import Memory
from tools.registry import get_ollama_tool_definitions, execute_tool

console = Console()


class Agent:

    def __init__(self):
        self.llm = OllamaClient()
        self.memory = Memory()
        self.is_running = False
        self._callbacks: list = []

    def add_callback(self, callback):
        self._callbacks.append(callback)

    async def _notify(self, event_type: str, data: dict):
        for cb in self._callbacks:
            try:
                if asyncio.iscoroutinefunction(cb):
                    await cb(event_type, data)
                else:
                    cb(event_type, data)
            except Exception:
                pass

    async def run(self, user_message: str) -> str:
        self.is_running = True
        self.memory.add_user_message(user_message)

        await self._notify("user_message", {"content": user_message})

        iterations = 0
        final_response = ""

        try:
            while iterations < config.MAX_ITERATIONS:
                iterations += 1

                await self._notify("thinking", {"iteration": iterations})

                tools = get_ollama_tool_definitions()
                response = self.llm.chat(
                    messages=self.memory.get_messages(),
                    tools=tools if tools else None,
                )

                if response.get("thinking"):
                    await self._notify("thinking_content", {
                        "content": response["thinking"]
                    })

                tool_calls = response.get("tool_calls", [])

                if not tool_calls:
                    final_response = response.get("content", "")
                    self.memory.add_assistant_message(final_response)
                    await self._notify("response", {"content": final_response})
                    break

                self.memory.add_tool_call(tool_calls)

                for tc in tool_calls:
                    func_info = tc.get("function", {})
                    tool_name = func_info.get("name", "unknown")
                    tool_args = func_info.get("arguments", {})

                    await self._notify("tool_call", {
                        "name": tool_name,
                        "arguments": tool_args,
                    })

                    result = await execute_tool(tool_name, tool_args)

                    await self._notify("tool_result", {
                        "name": tool_name,
                        "result": result,
                    })

                    self.memory.add_tool_result(tool_name, result)

                if response.get("content"):
                    await self._notify("intermediate", {
                        "content": response["content"]
                    })

            else:
                final_response = f"⚠️ Reached maximum iterations ({config.MAX_ITERATIONS}). Stopping."
                self.memory.add_assistant_message(final_response)
                await self._notify("response", {"content": final_response})

        except Exception as e:
            final_response = f"❌ Agent error: {type(e).__name__}: {str(e)}"
            self.memory.add_assistant_message(final_response)
            await self._notify("error", {"content": final_response})

        finally:
            self.is_running = False

        return final_response

    def run_sync(self, user_message: str) -> str:
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(asyncio.run, self.run(user_message)).result()
        else:
            return asyncio.run(self.run(user_message))

    def reset(self):
        self.memory.clear()

    def check_status(self) -> dict:
        ollama_ok = self.llm.is_available()
        return {
            "agent": "ready" if ollama_ok else "error",
            "ollama": "connected" if ollama_ok else "disconnected",
            "model": config.OLLAMA_MODEL,
            "memory": self.memory.get_summary(),
        }
