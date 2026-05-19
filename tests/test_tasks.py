import pytest

def test_create_task_success(client):
    response = client.post(
        "/tasks/",
        json={"title": "Test Task", "priority": 3},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["owner_id"] == 10

def test_create_task_422_short_title(client):
    response = client.post(
        "/tasks/",
        json={"title": "Te", "priority": 3},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 422

def test_create_task_401_no_header(client):
    response = client.post(
        "/tasks/",
        json={"title": "Test Task", "priority": 3}
    )
    assert response.status_code == 401

def test_user_sees_only_own_tasks(client):
    # User 10 creates a task
    client.post("/tasks/", json={"title": "Task 10", "priority": 1}, headers={"X-User-Id": "10"})
    # User 20 creates a task
    client.post("/tasks/", json={"title": "Task 20", "priority": 1}, headers={"X-User-Id": "20"})
    
    # User 10 lists tasks
    response = client.get("/tasks/", headers={"X-User-Id": "10"})
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Task 10"

def test_filter_tasks(client):
    headers = {"X-User-Id": "10"}
    client.post("/tasks/", json={"title": "Task 1", "priority": 1, "status": "todo"}, headers=headers)
    client.post("/tasks/", json={"title": "Task 2", "priority": 5, "status": "done"}, headers=headers)
    
    # Filter by status
    response = client.get("/tasks/?status=done", headers=headers)
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Task 2"
    
    # Filter by priority
    response = client.get("/tasks/?min_priority=3", headers=headers)
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Task 2"

def test_update_status_success(client):
    headers = {"X-User-Id": "10"}
    create_res = client.post("/tasks/", json={"title": "Task", "priority": 1}, headers=headers)
    task_id = create_res.json()["id"]
    
    response = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == "done"

def test_get_task_404_wrong_user(client):
    client.post("/tasks/", json={"title": "Task 10", "priority": 1}, headers={"X-User-Id": "10"})
    
    response = client.get("/tasks/1", headers={"X-User-Id": "20"})
    assert response.status_code == 404

def test_delete_task_success(client):
    headers = {"X-User-Id": "10"}
    create_res = client.post("/tasks/", json={"title": "Task", "priority": 1}, headers=headers)
    task_id = create_res.json()["id"]
    
    response = client.delete(f"/tasks/{task_id}", headers=headers)
    assert response.status_code == 204
    
    # Verify deleted
    get_res = client.get(f"/tasks/{task_id}", headers=headers)
    assert get_res.status_code == 404
