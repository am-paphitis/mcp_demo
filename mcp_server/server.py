from __future__ import annotations

import argparse
import os
from typing import Any, Literal

from mcp.server.fastmcp import FastMCP

from mcp_server import db_tools


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m mcp_server.server",
        description=(
            "Run the demo MCP server either as a local stdio server or as "
            "a remote-style Streamable HTTP server."
        ),
    )

    parser.add_argument(
        "--mode",
        choices=["local", "stdio", "remote", "http"],
        default=os.getenv("MCP_MODE", "local"),
        help=(
            "Run mode. 'local'/'stdio' uses stdin/stdout and is suitable for "
            "clients that launch the server process. 'remote'/'http' starts "
            "a long-running Streamable HTTP endpoint. Default: %(default)s"
        ),
    )
    parser.add_argument(
        "--host",
        default=os.getenv("MCP_HOST", "127.0.0.1"),
        help="Host interface for remote/http mode. Use 0.0.0.0 in Docker. Default: %(default)s",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("MCP_PORT", "8001")),
        help="Port for remote/http mode. Default: %(default)s",
    )
    parser.add_argument(
        "--path",
        default=os.getenv("MCP_PATH", "/mcp"),
        help=(
            "Streamable HTTP endpoint path for remote/http mode. "
            "Default: %(default)s"
        ),
    )
    parser.add_argument(
        "--stateless-http",
        action="store_true",
        default=os.getenv("MCP_STATELESS_HTTP", "").lower() in {"1", "true", "yes"},
        help="Use stateless Streamable HTTP if supported by the installed FastMCP SDK.",
    )

    return parser


def normalized_mode(mode: str) -> Literal["local", "remote"]:
    if mode in {"local", "stdio"}:
        return "local"
    if mode in {"remote", "http"}:
        return "remote"
    raise ValueError(f"Unsupported MCP mode: {mode}")


def create_mcp_server(
    *,
    mode: Literal["local", "remote"],
    host: str,
    port: int,
    path: str,
    stateless_http: bool,
) -> FastMCP:
    """Create the FastMCP instance.

    Important API detail:
    - FastMCP network settings belong on the constructor.
    - mcp.run(...) should only receive the transport.

    The constructor argument for the Streamable HTTP path has changed across
    examples/SDK versions. The preferred argument is `streamable_http_path`.
    If the installed SDK does not support it, we fall back to host/port only.
    """

    kwargs: dict[str, Any] = {"name": "coding-agent-demo-db"}

    if mode == "remote":
        kwargs.update(
            {
                "host": host,
                "port": port,
                "streamable_http_path": path,
                "stateless_http": stateless_http,
            }
        )

    try:
        return FastMCP(**kwargs)
    except TypeError:
        # Compatibility fallback for SDK versions that accept host/port but not
        # streamable_http_path/stateless_http in the constructor.
        kwargs.pop("streamable_http_path", None)
        kwargs.pop("stateless_http", None)
        return FastMCP(**kwargs)


def register_tools(mcp: FastMCP) -> FastMCP:
    @mcp.tool()
    def get_task_count() -> dict:
        """Return the total number of tasks in the SQLite database."""
        return db_tools.get_task_count()

    @mcp.tool()
    def list_open_tasks() -> dict:
        """Return all tasks that are not completed."""
        return db_tools.list_open_tasks()

    @mcp.tool()
    def list_recent_tasks(limit: int = 5) -> dict:
        """Return the most recently created tasks, newest first.

        Args:
            limit: Maximum number of tasks to return. Clamped between 1 and 50.
        """
        return db_tools.list_recent_tasks(limit=limit)

    @mcp.tool()
    def get_task_by_id(task_id: int) -> dict:
        """Return a single task by id, if it exists."""
        return db_tools.get_task_by_id(task_id=task_id)

    @mcp.tool()
    def get_completed_task_stats() -> dict:
        """Return total, completed, open, and completion-rate statistics."""
        return db_tools.get_completed_task_stats()

    return mcp


def main() -> None:
    args = build_parser().parse_args()
    mode = normalized_mode(args.mode)

    mcp = create_mcp_server(
        mode=mode,
        host=args.host,
        port=args.port,
        path=args.path,
        stateless_http=args.stateless_http,
    )
    register_tools(mcp)

    if mode == "local":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
