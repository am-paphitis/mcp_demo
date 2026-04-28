# AGENTS.md

## Project purpose

This is a teaching repository for demonstrating coding agents, local tools, and MCP servers.

The code should stay simple, explicit, and easy to explain in class.

## Development rules

- Prefer readability over clever abstractions.
- Keep the REST API small.
- Keep MCP tools read-only.
- Do not make the MCP server modify the database.
- Use SQLite through the standard library unless there is a strong reason not to.
- Run `pytest -q` before claiming the project is working.

## Tool use

Use the `dev_context` tool when you need to understand the local environment, Python version, operating system, or current Git branch.

## App commands

Install dependencies:

```bash
pip install -e '.[dev]'
```

Seed the database:

```bash
python -m app.seed
```

Run the API:

```bash
uvicorn app.main:app --reload
```

Run tests:

```bash
pytest -q
```

Run the local pytest tool:

```bash
python tools/run_pytest.py
```

Run the MCP server:

```bash
python -m mcp_server.server
```
