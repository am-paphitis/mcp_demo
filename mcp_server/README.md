# MCP Server

This server exposes read-only tools over the SQLite database used by the demo REST API.

Run locally:

```bash
python -m mcp_server.server
```

Example MCP client command configuration:

```json
{
  "command": "python",
  "args": ["-m", "mcp_server.server"],
  "env": {
    "DATABASE_PATH": "data/demo.db"
  }
}
```

Available tools:

- `get_task_count`
- `list_open_tasks`
- `list_recent_tasks`
- `get_task_by_id`
- `get_completed_task_stats`
