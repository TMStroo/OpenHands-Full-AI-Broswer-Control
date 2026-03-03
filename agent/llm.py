import json
import httpx
import config


class OllamaClient:

    def __init__(self):
        self.base_url = config.OLLAMA_BASE_URL
        self.model = config.OLLAMA_MODEL
        self.client = httpx.Client(timeout=120.0)

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": config.TEMPERATURE,
                "num_ctx": config.MAX_CONTEXT_TOKENS,
            },
        }

        if tools:
            payload["tools"] = tools

        try:
            response = self.client.post(
                f"{self.base_url}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

            message = data.get("message", {})
            result = {
                "content": message.get("content", ""),
                "tool_calls": message.get("tool_calls", []),
                "role": "assistant",
            }

            content = result["content"]
            if "<think>" in content and "</think>" in content:
                parts = content.split("</think>")
                result["thinking"] = parts[0].replace("<think>", "").strip()
                result["content"] = parts[-1].strip()

            return result

        except httpx.HTTPStatusError as e:
            return {
                "content": f"❌ Ollama API error: {e.response.status_code} — {e.response.text}",
                "tool_calls": [],
                "role": "assistant",
            }
        except httpx.ConnectError:
            return {
                "content": "❌ Cannot connect to Ollama. Is it running? Start it with `ollama serve`",
                "tool_calls": [],
                "role": "assistant",
            }
        except Exception as e:
            return {
                "content": f"❌ Unexpected error: {str(e)}",
                "tool_calls": [],
                "role": "assistant",
            }

    async def chat_async(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": config.TEMPERATURE,
                "num_ctx": config.MAX_CONTEXT_TOKENS,
            },
        }

        if tools:
            payload["tools"] = tools

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()

            message = data.get("message", {})
            result = {
                "content": message.get("content", ""),
                "tool_calls": message.get("tool_calls", []),
                "role": "assistant",
            }

            content = result["content"]
            if "<think>" in content and "</think>" in content:
                parts = content.split("</think>")
                result["thinking"] = parts[0].replace("<think>", "").strip()
                result["content"] = parts[-1].strip()

            return result

        except httpx.ConnectError:
            return {
                "content": "❌ Cannot connect to Ollama. Is it running?",
                "tool_calls": [],
                "role": "assistant",
            }
        except Exception as e:
            return {
                "content": f"❌ Error: {str(e)}",
                "tool_calls": [],
                "role": "assistant",
            }

    def is_available(self) -> bool:
        try:
            resp = self.client.get(f"{self.base_url}/api/tags")
            resp.raise_for_status()
            models = [m["name"] for m in resp.json().get("models", [])]
            return any(self.model.split(":")[0] in m for m in models)
        except Exception:
            return False
