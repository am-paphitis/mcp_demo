def test_create_and_list_tasks(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Implement demo", "description": "Build the first version."},
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["id"] == 1
    assert created["title"] == "Implement demo"
    assert created["completed"] is False

    list_response = client.get("/tasks")
    assert list_response.status_code == 200
    assert list_response.json() == [created]


def test_get_missing_task_returns_404(client):
    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_mark_task_completed(client):
    created = client.post("/tasks", json={"title": "Run tests"}).json()

    response = client.patch(f"/tasks/{created['id']}/complete", json={"completed": True})

    assert response.status_code == 200
    body = response.json()
    assert body["completed"] is True


def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Temporary task"}).json()

    delete_response = client.delete(f"/tasks/{created['id']}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/tasks/{created['id']}")
    assert get_response.status_code == 404
