import os
import subprocess
import platform

import config
from tools.registry import tool


@tool(
    name="run_command",
    description="Run a terminal/shell command. Has safety restrictions — dangerous commands are blocked.",
    parameters={
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "The command to execute"
            }
        },
        "required": ["command"]
    }
)
def run_command(command: str) -> str:
    cmd_lower = command.lower().strip()
    for blocked in config.BLOCKED_COMMANDS:
        if blocked.lower() in cmd_lower:
            return f"🛑 BLOCKED: Command contains '{blocked}' which is restricted for safety."

    gui_prefixes = ["start ", "start.", "explorer ", "notepad ", "calc", "mspaint"]
    is_gui_command = any(cmd_lower.startswith(p) for p in gui_prefixes)

    try:
        if is_gui_command:
            subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=os.path.expanduser("~"),
            )
            return f"✅ Launched: {command}"
        else:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=os.path.expanduser("~"),
            )

            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += "\n⚠️ STDERR:\n" + result.stderr
            if result.returncode != 0:
                output += f"\n❌ Exit code: {result.returncode}"
            else:
                output = output or "✅ Command completed (no output)"

            if len(output) > 3000:
                output = output[:3000] + "\n... (output truncated)"

            return output
    except subprocess.TimeoutExpired:
        return "⏰ Command timed out after 30 seconds"
    except Exception as e:
        return f"❌ Command error: {str(e)}"


@tool(
    name="open_program",
    description="Open a program/application by name (e.g., 'notepad', 'calc', 'opera gx').",
    parameters={
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "Name of the program to open"
            }
        },
        "required": ["name"]
    }
)
def open_program(name: str) -> str:
    programs = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "calc": "calc.exe",
        "paint": "mspaint.exe",
        "explorer": "explorer.exe",
        "file explorer": "explorer.exe",
        "cmd": "cmd.exe",
        "terminal": "wt.exe",
        "powershell": "powershell.exe",
        "task manager": "taskmgr.exe",
        "opera gx": config.OPERA_GX_EXECUTABLE,
        "vscode": "code",
        "vs code": "code",
    }

    executable = programs.get(name.lower(), name)

    try:
        subprocess.Popen(
            executable,
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return f"✅ Opened: {name}"
    except Exception as e:
        return f"❌ Could not open '{name}': {str(e)}"


@tool(
    name="list_files",
    description="List files and folders in a directory.",
    parameters={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Directory path to list (e.g., '/path/to/dir')"
            }
        },
        "required": ["path"]
    }
)
def list_files(path: str) -> str:
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        return f"❌ Path does not exist: {path}"
    if not os.path.isdir(path):
        return f"❌ Not a directory: {path}"

    try:
        entries = os.listdir(path)
        items = []
        for entry in sorted(entries)[:50]:
            full_path = os.path.join(path, entry)
            if os.path.isdir(full_path):
                items.append(f"  📁 {entry}/")
            else:
                size = os.path.getsize(full_path)
                if size < 1024:
                    size_str = f"{size}B"
                elif size < 1048576:
                    size_str = f"{size/1024:.1f}KB"
                else:
                    size_str = f"{size/1048576:.1f}MB"
                items.append(f"  📄 {entry} ({size_str})")

        header = f"📂 {path} ({len(entries)} items)"
        if len(entries) > 50:
            header += " (showing first 50)"
        return header + "\n" + "\n".join(items) if items else header + "\n  (empty)"
    except PermissionError:
        return f"🛑 Permission denied: {path}"
    except Exception as e:
        return f"❌ Error listing '{path}': {str(e)}"


@tool(
    name="get_system_info",
    description="Get system information (OS, CPU, memory, etc.).",
    parameters={
        "type": "object",
        "properties": {},
    }
)
def get_system_info() -> str:
    import psutil
    info = [
        f"🖥️ System Information",
        f"  OS: {platform.system()} {platform.release()}",
        f"  Machine: {platform.machine()}",
        f"  Processor: {platform.processor()}",
        f"  Python: {platform.python_version()}",
    ]
    try:
        import psutil
        mem = psutil.virtual_memory()
        info.append(f"  RAM: {mem.total / (1024**3):.1f} GB (used: {mem.percent}%)")
        info.append(f"  CPU cores: {psutil.cpu_count()}")
    except ImportError:
        pass
    return "\n".join(info)
