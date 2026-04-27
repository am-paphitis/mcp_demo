from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterator

DEFAULT_DATABASE_PATH = "data/demo.db"


def get_database_path() -> str:
    return os.environ.get("DATABASE_PATH", DEFAULT_DATABASE_PATH)


def ensure_data_directory(database_path: str | None = None) -> None:
    path = Path(database_path or get_database_path())
    if path.parent:
        path.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_connection(database_path: str | None = None) -> Iterator[sqlite3.Connection]:
    db_path = database_path or get_database_path()
    ensure_data_directory(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(database_path: str | None = None) -> None:
    with get_connection(database_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )


def reset_db(database_path: str | None = None) -> None:
    with get_connection(database_path) as conn:
        conn.execute("DROP TABLE IF EXISTS tasks")
    init_db(database_path)


def now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def row_to_task(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"],
    }


def create_task(title: str, description: str | None = None) -> dict:
    init_db()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (title, description, completed, created_at)
            VALUES (?, ?, 0, ?)
            """,
            (title, description, now_iso()),
        )
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return row_to_task(row)


def list_tasks() -> list[dict]:
    init_db()
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY id ASC").fetchall()
        return [row_to_task(row) for row in rows]


def get_task(task_id: int) -> dict | None:
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return row_to_task(row) if row else None


def set_task_completed(task_id: int, completed: bool) -> dict | None:
    init_db()
    with get_connection() as conn:
        conn.execute(
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (1 if completed else 0, task_id),
        )
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return row_to_task(row) if row else None


def delete_task(task_id: int) -> bool:
    init_db()
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0


def database_is_available() -> bool:
    try:
        init_db()
        with get_connection() as conn:
            conn.execute("SELECT 1").fetchone()
        return True
    except sqlite3.Error:
        return False
