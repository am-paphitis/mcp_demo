from app import db


def test_database_create_and_retrieve_task(tmp_path, monkeypatch):
    database_path = tmp_path / "unit.db"
    monkeypatch.setenv("DATABASE_PATH", str(database_path))
    db.reset_db(str(database_path))

    task = db.create_task("Check database", "Make sure inserts work.")
    loaded = db.get_task(task["id"])

    assert loaded == task
    assert loaded["completed"] is False


def test_database_completed_stats_can_be_derived(tmp_path, monkeypatch):
    database_path = tmp_path / "unit.db"
    monkeypatch.setenv("DATABASE_PATH", str(database_path))
    db.reset_db(str(database_path))

    first = db.create_task("Open task")
    second = db.create_task("Closed task")
    db.set_task_completed(second["id"], True)

    tasks = db.list_tasks()
    completed = [task for task in tasks if task["completed"]]
    open_tasks = [task for task in tasks if not task["completed"]]

    assert len(tasks) == 2
    assert len(completed) == 1
    assert len(open_tasks) == 1
    assert open_tasks[0]["id"] == first["id"]
