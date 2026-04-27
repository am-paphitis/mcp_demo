from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from mcp_server import db_tools

mcp = FastMCP("coding-agent-demo-db")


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


if __name__ == "__main__":
    mcp.run()
