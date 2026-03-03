"""
OpenHands — Configuration Settings
Centralized configuration for the agent, server, and LLM.
"""
import os

# ═══════════════════════════════════════════════════════════════
# Server Settings
# ═══════════════════════════════════════════════════════════════
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5000
AUTH_TOKEN = "openhands-secret-token"

# ═══════════════════════════════════════════════════════════════
# LLM Settings (Ollama)
# ═══════════════════════════════════════════════════════════════
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5-coder:7b"  # Default model with tool-calling support
TEMPERATURE = 0.0
MAX_CONTEXT_TOKENS = 4096

# ═══════════════════════════════════════════════════════════════
# Agent Settings
# ═══════════════════════════════════════════════════════════════
MAX_ITERATIONS = 10
BLOCKED_COMMANDS = ["rm -rf", "format", "shutdown", "del /s", "rd /s"]
OPERA_GX_EXECUTABLE = "launcher.exe"  # Default for Opera GX
BROWSER_PROFILE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".browser_profile")
