from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

DEFAULT_DATABASE_PATH = "data/demo.db"


def get_database_path() -> str:
    return os.environ.get("DATABASE_PATH", DEFAULT_DATABASE_PATH)


@contextmanager
def readonly_connection(database_path: str | None = None) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection intended for read-only MCP tools.

    SQLite's URI mode is used when the database exists. If the database does not
    exist yet, we create the directory and connect normally so callers receive a
    useful empty-database error rather than a confusing file-not-found error.
    """
    db_path = Path(database_path or get_database_path())
    db_path.parent.mkdir(parents=True, exist_ok=True)

    if db_path.exists():
        uri = f"file:{db_path}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
    else:
        conn = sqlite3.connect(db_path)

    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"],
    }


def get_task_count() -> dict:
    with readonly_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS count FROM tasks").fetchone()
        return {"count": int(row["count"])}


def list_open_tasks() -> dict:
    with readonly_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM tasks
            WHERE completed = 0
            ORDER BY id ASC
            """
        ).fetchall()
        return {"tasks": [row_to_dict(row) for row in rows]}


def list_recent_tasks(limit: int = 5) -> dict:
    safe_limit = max(1, min(int(limit), 50))
    with readonly_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM tasks
            ORDER BY id DESC
            LIMIT ?
            """,
            (safe_limit,),
        ).fetchall()
        return {"limit": safe_limit, "tasks": [row_to_dict(row) for row in rows]}


def get_task_by_id(task_id: int) -> dict:
    with readonly_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (int(task_id),)).fetchone()
        if row is None:
            return {"found": False, "task": None}
        return {"found": True, "task": row_to_dict(row)}


def get_completed_task_stats() -> dict:
    with readonly_connection() as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) AS completed,
                SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) AS open
            FROM tasks
            """
        ).fetchone()

        total = int(row["total"] or 0)
        completed = int(row["completed"] or 0)
        open_count = int(row["open"] or 0)
        completion_rate = completed / total if total else 0.0

        return {
            "total": total,
            "completed": completed,
            "open": open_count,
            "completion_rate": completion_rate,
        }
