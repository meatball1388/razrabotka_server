import pytest

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_get_me(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "admin"})
    assert response.status_code == 200
    assert response.json()["id"] == 10
    assert response.json()["role"] == "admin"

def test_401_no_header(client):
    response = client.get("/users/me")
    assert response.status_code == 401

def test_admin_stats_access(client):
    # Regular user 403
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403
    
    # Admin 200
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "admin"})
    assert response.status_code == 200
    assert "total_tasks" in response.json()

def test_admin_can_delete_any_task(client):
    # User 10 creates task
    create_res = client.post("/tasks/", json={"title": "Task 10", "priority": 1}, headers={"X-User-Id": "10"})
    task_id = create_res.json()["id"]
    
    # Admin deletes it
    response = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert response.status_code == 204
    
    # Verify deleted
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404

def test_user_cannot_delete_any_task_via_admin_route(client):
    response = client.delete("/admin/tasks/1", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403
