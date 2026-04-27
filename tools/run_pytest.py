from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def run_pytest(targets: list[str] | None = None) -> dict:
    """Run pytest and return structured output for an agent runtime."""
    repo_root = Path(__file__).resolve().parents[1]
    command = [sys.executable, "-m", "pytest", "-q"]
    if targets:
        command.extend(targets)

    completed = subprocess.run(
        command,
        cwd=repo_root,
        text=True,
        capture_output=True,
        check=False,
    )

    return {
        "command": command,
        "exit_code": completed.returncode,
        "passed": completed.returncode == 0,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def main() -> int:
    targets = sys.argv[1:] or None
    result = run_pytest(targets)
    print(json.dumps(result, indent=2))
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
