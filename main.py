import argparse
import asyncio
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config


def main():
    parser = argparse.ArgumentParser(
        description="OpenHands — Local AI Agent with Computer Control",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --terminal          Start in terminal mode
  python main.py --server            Start server only
  python main.py --both              Start both terminal + server
  python main.py --terminal --port 9999  Custom server port
        """
    )

    parser.add_argument("--terminal", "-t", action="store_true", help="Start terminal CLI mode")
    parser.add_argument("--server", "-s", action="store_true", help="Start web server")
    parser.add_argument("--both", "-b", action="store_true", help="Start both terminal and server")
    parser.add_argument("--port", "-p", type=int, default=config.SERVER_PORT, help="Server port")
    parser.add_argument("--token", type=str, default=None, help="Override auth token")

    args = parser.parse_args()

    if args.port != config.SERVER_PORT:
        config.SERVER_PORT = args.port
    if args.token:
        config.AUTH_TOKEN = args.token

    if not args.terminal and not args.server and not args.both:
        args.terminal = True

    import tools.browser_tools
    import tools.system_tools
    import tools.file_tools

    if args.both:
        def run_server():
            from server.api import start_server
            start_server()

        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()

        from cli.terminal import start_terminal
        start_terminal()

    elif args.server:
        from server.api import start_server
        start_server()

    elif args.terminal:
        from cli.terminal import start_terminal
        start_terminal()


if __name__ == "__main__":
    main()
