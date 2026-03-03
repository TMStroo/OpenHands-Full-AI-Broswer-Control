import asyncio
import sys
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.text import Text
from rich.prompt import Prompt
from rich.live import Live
from rich.spinner import Spinner
from rich import box

import config
from agent.core import Agent


console = Console()


def print_banner():
    banner = """
[bold cyan]
  ██████╗ ██████╗ ███████╗███╗   ██╗██╗  ██╗ █████╗ ███╗   ██╗██████╗ ███████╗
 ██╔═══██╗██╔══██╗██╔════╝████╗  ██║██║  ██║██╔══██╗████╗  ██║██╔══██╗██╔════╝
 ██║   ██║██████╔╝█████╗  ██╔██╗ ██║███████║███████║██╔██╗ ██║██║  ██║███████╗
 ██║   ██║██╔═══╝ ██╔══╝  ██║╚██╗██║██╔══██║██╔══██║██║╚██╗██║██║  ██║╚════██║
 ╚██████╔╝██║     ███████╗██║ ╚████║██║  ██║██║  ██║██║ ╚████║██████╔╝███████║
  ╚═════╝ ╚═╝     ╚══════╝╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝ ╚══════╝
[/bold cyan]
[dim]Local AI Agent with Computer Control[/dim]
[dim]Model: [bold]{model}[/bold] via Ollama[/dim]
    """.format(model=config.OLLAMA_MODEL)

    console.print(banner)


def event_callback(event_type: str, data: dict):
    if event_type == "thinking":
        console.print(f"  [dim]🧠 Thinking... (step {data['iteration']})[/dim]")
    elif event_type == "thinking_content":
        console.print(Panel(
            data["content"][:200] + ("..." if len(data["content"]) > 200 else ""),
            title="Reasoning",
            border_style="dim",
            box=box.ROUNDED,
        ))
    elif event_type == "tool_call":
        args_str = ", ".join(f"{k}={repr(v)[:50]}" for k, v in data["arguments"].items())
        console.print(f"  [bold yellow]🔧 {data['name']}[/bold yellow]({args_str})")
    elif event_type == "tool_result":
        result = data["result"]
        if len(result) > 300:
            result = result[:300] + "..."
        console.print(Panel(
            result,
            title=f"📦 {data['name']} result",
            border_style="green",
            box=box.SIMPLE,
        ))
    elif event_type == "response":
        console.print()
        console.print(Panel(
            Markdown(data["content"]),
            title="🤖 OpenHands",
            border_style="bold cyan",
            box=box.DOUBLE,
            padding=(1, 2),
        ))
    elif event_type == "error":
        console.print(Panel(
            data["content"],
            title="❌ Error",
            border_style="bold red",
        ))


async def terminal_loop():
    print_banner()

    agent = Agent()
    agent.add_callback(event_callback)

    status = agent.check_status()
    if status["ollama"] == "connected":
        console.print(f"[green]✅ Ollama connected — model: {status['model']}[/green]")
    else:
        console.print("[red]❌ Ollama not connected! Start it with: ollama serve[/red]")
        return

    console.print(f"[dim]Type your message and press Enter. Type 'quit' to exit, 'reset' to clear memory.[/dim]\n")

    while True:
        try:
            user_input = Prompt.ask("[bold green]You[/bold green]")
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye! 👋[/dim]")
            break

        if not user_input.strip():
            continue

        cmd = user_input.strip().lower()
        if cmd in ("quit", "exit", "q"):
            console.print("[dim]Goodbye! 👋[/dim]")
            break
        elif cmd == "reset":
            agent.reset()
            console.print("[yellow]🔄 Memory cleared.[/yellow]")
            continue
        elif cmd == "status":
            status = agent.check_status()
            console.print(Panel(
                "\n".join(f"  {k}: {v}" for k, v in status.items()),
                title="Status",
                border_style="blue",
            ))
            continue

        console.print()
        await agent.run(user_input)
        console.print()


def start_terminal():
    asyncio.run(terminal_loop())
