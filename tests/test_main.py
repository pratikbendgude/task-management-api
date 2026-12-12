#!/usr/bin/env python3


from fastapi.testclient import TestClient
from app.main import app
import pytest 
from app import main, models, schemas
from app.models import Tasks


def test_get_task(client, db_session):
    task = models.Tasks(
        title="Test task",
        description="Testing database integration",
        priority="high",
        status="pending"
    )

    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.get(f"/tasks/{task.id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Test task"
    assert response.json()["priority"] == "high"


def test_get_task_not_found(client):
    
    response = client.get(f"/tasks/99999")

    assert response.status_code == 404
    assert response.json() == {"detail":"Task not found"}


def test_create_task(client, db_session):
    new_task = {
        "title": "Learn pytest",
        "description": "Practise POST requests",
        "priority": "high",
        "status": "pending",
        "due_date": "2026-12-12"
    }
    response = client.post("/tasks/",json=new_task)

    assert response.status_code == 201
    assert isinstance(response.json()["id"], int)
    assert response.json()["title"] == new_task["title"]
    assert response.json()["priority"] == new_task["priority"]
    assert response.json()["created_at"] is not None
    assert response.json()["due_date"] == new_task["due_date"]
    saved_task = db_session.get(Tasks, response.json()["id"])

    assert saved_task is not None
    assert saved_task.title == new_task["title"]
    assert saved_task.priority == new_task["priority"]

"""
def test_update_task(client, db_session):
    new_task = {

            "title": "Old title",
            "priority": "low",
            "status": "pending",
        }
    updated_task = {
        "title": "Updated title",
        "priority":"high"

    }
    
    db_session.add(new_task)
    db_session.commit()
    db_session.refresh(new_task)
    
"""
    



"""
client = TestClient(app)

@pytest.fixture
def sample_data():
    return [
        {
            "id": 1,
            "title": "Learn pytest",
            "description": "Understand fixtures",
            "priority": "high",
            "status": "pending",
            "created_at": "2026-12-07T10:00:00",
            "due_date": "2026-12-10"
        }
    ]

@pytest.fixture
def filtering_sample_data():
    return [
    {
        "id": 1,
        "title": "Learn pytest",
        "description": "Understand fixtures and API testing",
        "priority": "high",
        "status": "pending",
        "created_at": "2026-12-07T10:00:00",
        "due_date": "2026-12-10"
    },
    {
        "id": 2,
        "title": "Practise SQL",
        "description": "Revise joins and subqueries",
        "priority": "medium",
        "status": "in_progress",
        "created_at": "2026-12-07T11:00:00",
        "due_date": "2026-12-12"
    },
    {
        "id": 3,
        "title": "Build API",
        "description": "Implement task management endpoints",
        "priority": "low",
        "status": "completed",
        "created_at": "2026-12-07T12:00:00",
        "due_date": "2026-12-09"
    },
    {
        "id": 4,
        "title": "Prepare hackathon",
        "description": "Plan backend architecture",
        "priority": "high",
        "status": "completed",
        "created_at": "2026-12-07T13:00:00",
        "due_date": "2026-12-15"
    }
    ]





def test_get_all_tasks(sample_data, monkeypatch):
    monkeypatch.setattr(main, "data", sample_data)
    response = client.get("/tasks/list")
    
    assert response.status_code == 200
    assert response.json() == sample_data


def test_get_task_by_id(sample_data, monkeypatch):
    monkeypatch.setattr(main, "data", sample_data)
    response = client.get("/tasks/1")
    
    assert response.status_code == 200
    assert response.json() == sample_data[0]

def test_get_nonexistent_task(sample_data, monkeypatch):
    monkeypatch.setattr(main, "data", sample_data)
    response = client.get("/tasks/999")
    
    assert response.status_code == 404
    assert response.json() == {"detail":"Task not found"}


def test_create_task(sample_data, monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    new_task = {
        "title": "Learn pytest",
        "description": "Practise POST requests",
        "priority": "high",
        "status": "pending",
        "due_date": "2026-12-12"
    }
    response = client.post("/tasks/",json=new_task)

    assert response.status_code == 201
    assert response.json()["id"] == 2
    assert response.json()["title"] == new_task["title"]
    assert response.json()["priority"] == new_task["priority"]
    assert len(main.data) == 2

def test_update_task(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    update_data = {
        "title": "Learn pytest properly"
    }
    response = client.patch("/tasks/1",json=update_data)
    assert response.status_code == 200
    assert response.json()["title"] == update_data["title"]
    assert response.json()["priority"] == "high"
    assert response.json()["status"] == "pending"


def test_update_nonexistent_task(sample_data, monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    update_data = {
        "title": "Updated title"
    }
    response = client.patch("/tasks/999",json=update_data)

    assert response.status_code == 404
    assert response.json() == {"detail":"Task not found"}


def test_update_task_with_empty_payload(sample_data, monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    response = client.patch("/tasks/1",json={})

    assert response.status_code == 400
    assert response.json() == {"detail":"No changes mentioned"}


def test_delete_existing_task(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    response = client.delete("/tasks/1")
    exists = any(task.get("id") == 1 for task in main.data)

    assert response.status_code == 204
    assert exists is False

def test_delete_nonexisting_task(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.json() == {"detail":"Task not found"}


def test_create_task_with_invalid_priority(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    invalid_task = {
        "title": "Learn pytest",
        "priority": "urgent",
        "status": "pending"
    }
    response = client.post("/tasks/",json=invalid_task)

    assert response.status_code == 422

def test_create_task_with_missing_title(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    invalid_task = {
        "priority": "high",
        "status": "pending"
    }
    response = client.post("/tasks/",json=invalid_task)

    assert response.status_code == 422

def test_create_task_with_empty_title(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    invalid_task = {
        "title": "",
        "priority": "high",
        "status": "pending"
    }
    response = client.post("/tasks/",json=invalid_task)

    assert response.status_code == 422

def test_create_task_with_invalid_status(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    invalid_task = {
        "title": "Learn pytest",
        "priority": "high",
        "status": "started"
    }
    response = client.post("/tasks/",json=invalid_task)
    
    assert response.status_code == 422

def test_update_task_with_invalid_priority(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    update_data = {
        "priority": "urgent"
    }
    response = client.patch("/tasks/1",json=update_data)
        
    assert response.status_code == 422

def test_update_task_with_invalid_status(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    update_data = {
        "status": "started"
    }
    response = client.patch("/tasks/1",json=update_data)
            
    assert response.status_code == 422

def test_update_task_with_empty_title(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    update_data = {
        "title": ""
    }
    response = client.patch("/tasks/1",json=update_data)
            
    assert response.status_code == 422

def test_update_task_with_null_title(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    update_data = {
        "title": None
    }
    response = client.patch("/tasks/1",json=update_data)
            
    assert response.status_code == 422


def test_filter_tasks_by_priority(filtering_sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",filtering_sample_data)
    response = client.get("/tasks/priority/high")
    all_high = all(task.get("priority") == "high" for task in response.json())

    assert response.status_code == 200
    assert all_high is True
    assert len(response.json()) == 2

def test_filter_tasks_by_priority_no_matches(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    response = client.get("/tasks/priority/low")

    assert response.status_code == 200
    assert response.json() == []

def test_filter_tasks_by_status(filtering_sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",filtering_sample_data)
    response = client.get("/tasks/status/completed")
    all_completed = all(task.get("status") == "completed" for task in response.json())

    assert response.status_code == 200
    assert all_completed is True
    assert len(response.json()) == 2

def test_filter_tasks_by_status_no_matches(sample_data,monkeypatch):
    monkeypatch.setattr(main,"data",sample_data)
    response = client.get("/tasks/status/completed")

    assert response.status_code == 200
    assert response.json() == []

def test_filter_tasks_by_invalid_priority(sample_data, monkeypatch):
    monkeypatch.setattr(main, "data", sample_data)
    response = client.get("/tasks/priority/urgent")

    assert response.status_code == 422

def test_filter_tasks_by_invalid_status(sample_data, monkeypatch):
    monkeypatch.setattr(main, "data", sample_data)
    response = client.get("/tasks/status/started")

    assert response.status_code == 422

def test_update_task_clear_description(sample_data, monkeypatch):
    monkeypatch.setattr(main, "data", sample_data)

    response = client.patch("/tasks/1", json={"description": None})

    assert response.status_code == 200
    assert response.json()["description"] is None
    assert main.data[0]["description"] is None


def test_update_task_with_null_title(sample_data, monkeypatch):
    monkeypatch.setattr(main, "data", sample_data)

    response = client.patch("/tasks/1", json={"title": None})

    assert response.status_code == 422
    assert main.data[0]["title"] == "Learn pytest"


"""