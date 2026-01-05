#!/usr/bin/env python3
"""
Recursive Web - Application Entry Point

A mind-bending recursive web experience where pages embed 
smaller versions of themselves infinitely.
"""

import os
import sys
import argparse

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.backend.server import create_app, run_server


def main():
    """Main entry point for the Recursive Web application.

    Parses command-line arguments for host, port, and debug mode,
    then starts the Flask server. Handles graceful shutdown on
    keyboard interrupt.

    Raises:
        SystemExit: With code 0 on normal shutdown (Ctrl+C),
            or code 1 if server fails to start.
    """
    parser = argparse.ArgumentParser(
        description="Recursive Web - An infinite recursive web experience",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py                    # Start server on default port 5000
  python run.py --port 8080        # Start server on port 8080
  python run.py --debug            # Start with debug mode enabled
  python run.py --host 127.0.0.1   # Bind to localhost only
        """
    )
    
    parser.add_argument(
        "--host",
        default=os.environ.get("HOST", "0.0.0.0"),
        help="Host to bind to (default: 0.0.0.0)"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT", 5000)),
        help="Port to listen on (default: 5000)"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        default=os.environ.get("DEBUG", "").lower() == "true",
        help="Enable debug mode"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="Recursive Web 1.0.0"
    )
    
    args = parser.parse_args()
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║                    RECURSIVE WEB                         ║
║        An Infinite Recursive Web Experience              ║
╠══════════════════════════════════════════════════════════╣
║  Server starting at http://{args.host}:{args.port:<5}                   ║
║  Debug mode: {'Enabled' if args.debug else 'Disabled':<10}                              ║
║  Press Ctrl+C to stop                                    ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    try:
        run_server(host=args.host, port=args.port, debug=args.debug)
    except KeyboardInterrupt:
        print("\nServer stopped.")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
