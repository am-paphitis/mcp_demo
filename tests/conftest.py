import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    database_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_PATH", str(database_path))

    # Import after setting DATABASE_PATH so the app uses the test DB.
    from app import db
    from app.main import app

    db.reset_db(str(database_path))
    with TestClient(app) as test_client:
        yield test_client
