class Memory:

    def __init__(self):
        self.messages = []
        self.add_system_message("You are OpenHands, a helpful AI assistant with computer control capabilities.")

    def add_system_message(self, content: str):
        self.messages.append({"role": "system", "content": content})

    def add_user_message(self, content: str):
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str):
        self.messages.append({"role": "assistant", "content": content})

    def add_tool_call(self, tool_calls: list):
        self.messages.append({
            "role": "assistant",
            "content": None,
            "tool_calls": tool_calls
        })

    def add_tool_result(self, tool_name: str, result: str):
        self.messages.append({
            "role": "tool",
            "name": tool_name,
            "content": result
        })

    def get_messages(self) -> list[dict]:
        return self.messages

    def clear(self):
        system_msg = next((m for m in self.messages if m["role"] == "system"), None)
        self.messages = [system_msg] if system_msg else []

    def get_summary(self) -> dict:
        return {
            "count": len(self.messages),
            "size_kb": round(len(str(self.messages)) / 1024, 2)
        }
