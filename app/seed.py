from __future__ import annotations

from app import db

SEED_TASKS = [
    ("Write lab instructions", "Prepare notes explaining coding agents."),
    ("Run pytest", "Use a local tool to run the test suite."),
    ("Inspect SQLite database", "Use MCP tools to retrieve database information."),
    ("Demo MCP server", "Connect OpenCode or Codex to the MCP server."),
]


def seed(reset: bool = False) -> None:
    if reset:
        db.reset_db()
    else:
        db.init_db()

    existing = db.list_tasks()
    if existing:
        print(f"Database already contains {len(existing)} tasks. Nothing seeded.")
        return

    for title, description in SEED_TASKS:
        db.create_task(title=title, description=description)

    print(f"Seeded {len(SEED_TASKS)} tasks into {db.get_database_path()}.")


if __name__ == "__main__":
    seed(reset=False)
