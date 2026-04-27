from __future__ import annotations

from fastapi import FastAPI, HTTPException, status

from app import db
from app.models import HealthResponse, Task, TaskCreate, TaskUpdate

app = FastAPI(title="Coding Agent Demo API", version="0.1.0")


@app.on_event("startup")
def startup() -> None:
    db.init_db()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok" if db.database_is_available() else "error",
        database=db.get_database_path(),
    )


@app.get("/tasks", response_model=list[Task])
def list_tasks() -> list[dict]:
    return db.list_tasks()


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> dict:
    return db.create_task(title=payload.title, description=payload.description)


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> dict:
    task = db.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}/complete", response_model=Task)
def complete_task(task_id: int, payload: TaskUpdate) -> dict:
    task = db.set_task_completed(task_id, completed=payload.completed)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    deleted = db.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
