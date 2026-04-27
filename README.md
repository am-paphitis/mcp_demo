# Coding Agent Demo Repo

A small teaching repository for demonstrating coding agents, local tools, and MCP servers.

The project contains:

- A simple FastAPI REST service backed by SQLite.
- A pytest test suite.
- A local tool that runs pytest and returns structured output.
- A small MCP server exposing read-only database inspection tools.
- Dockerfiles and Docker Compose for demo deployment.

## Architecture

```text
Coding Agent: OpenCode / Codex / other
        |
        | local tool call
        v
 tools/run_pytest.py  ---> pytest tests/

Coding Agent
        |
        | MCP client
        v
 mcp_server/server.py ---> SQLite database

FastAPI app ---------> SQLite database
```

## Quick local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
python -m app.seed
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Run tests:

```bash
pytest -q
```

Run the local tool:

```bash
python tools/run_pytest.py
python tools/run_pytest.py tests/test_tasks_api.py
```

## Run with Docker Compose

```bash
docker compose up --build
```

The API will be available at:

```text
http://localhost:8000
```

## MCP server

The MCP server is intentionally small and read-only. It exposes tools such as:

- `get_task_count`
- `list_open_tasks`
- `list_recent_tasks`
- `get_task_by_id`
- `get_completed_task_stats`

Run it directly with:

```bash
python -m mcp_server.server
```

Most MCP clients expect a command-based configuration. For example, the command can be:

```bash
python -m mcp_server.server
```

with the working directory set to this repository root.

## Teaching point

This repo is designed to show three layers:

1. A normal software project: FastAPI + SQLite.
2. A simple local tool: `tools/run_pytest.py`.
3. A reusable external capability: `mcp_server/server.py`.
