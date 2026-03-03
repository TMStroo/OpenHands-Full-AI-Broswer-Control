# OpenHands

OpenHands is a local AI agent designed for computer control and browser automation. It leverages local Large Language Models via Ollama to execute complex tasks through a modular tool system. The project provides both a rich terminal interface and a FastAPI-based server for remote access.

## Architecture

The system is built on a loop that coordinates reasoning and execution.

```mermaid
graph TD
    A[User Interface] --> B[Controller]
    B --> C[Agent Core]
    C --> D[Conversation Memory]
    C --> E[LLM Provider - Ollama]
    C --> F[Tool Registry]
    F --> G[System Tools]
    F --> H[Browser Tools]
    F --> I[File Tools]
    G --> J[Host Operating System]
    H --> J
    I --> J
    E --> C
```

### Components

1.  **Agent Core**: Manages the main execution loop. It handles the transition between observation, reasoning, and action by maintaining state and coordinating between the LLM and available tools.
2.  **LLM Integration**: Uses Ollama for local inference. It supports tool-calling models like Qwen2.5-Coder to parse user intent into executable function calls.
3.  **Tool Registry**: A decorator-based system that exposes Python functions to the LLM. It handles argument validation and output truncation to optimize context window usage.
4.  **Persistent Memory**: Stores conversation history and tool results, ensuring the agent maintains context across multiple steps of a task.
5.  **Multi-Interface Support**:
    - **CLI**: A terminal interface using the Rich library for real-time thought streaming and tool execution feedback.
    - **REST/WebSocket API**: A FastAPI server that enables remote control and real-time event streaming.

## Installation

### Prerequisites

- Python 3.10 or higher
- Ollama with a tool-calling model (e.g., qwen2.5-coder:7b)
- Playwright for browser automation

### Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Install Playwright browser:

   ```bash
   playwright install chromium
   ```

3. Configure settings in `config.py`.

## Usage

Start the agent in your preferred mode:

```bash
# Terminal mode
python main.py --terminal

# Server mode
python main.py --server

# Both modes
python main.py --both
```

## Security and Safety

The system includes a safety layer in the System Tools module to block restricted commands. Configuration settings allow for defining blocked patterns and managing authentication tokens for API access.
