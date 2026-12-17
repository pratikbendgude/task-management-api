#!/usr/bin/env python3
import pytest

from app import models



# Test data fixtures


@pytest.fixture
def sample_user(db_session):
    user = models.Users(
        username="testuser",
        email="testuser@example.com",
        password_hash="test_hash",
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def sample_project(db_session, sample_user):
    project = models.Projects(
        name="Test Project",
        description="Project for testing",
        owner_id=sample_user.id,
    )

    db_session.add(project)
    db_session.flush()

    return project


@pytest.fixture
def sample_category(db_session):
    category = models.Categories(
        name="Testing",
        description="Category for testing",
    )

    db_session.add(category)
    db_session.flush()

    return category


@pytest.fixture
def sample_task(db_session, sample_project, sample_user):
    task = models.Tasks(
        title="Test Task",
        description="Task for testing",
        project_id=sample_project.id,
        assigned_to=sample_user.id,
        priority="high",
        status="pending",
    )

    db_session.add(task)
    db_session.flush()

    return task


# PROJECT TESTS

def test_create_project(client, sample_user):
    project_data = {
        "name": "New Project",
        "description": "Testing project creation",
        "owner_id": sample_user.id,
    }

    response = client.post("/projects/", json=project_data)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == project_data["name"]
    assert data["description"] == project_data["description"]
    assert data["owner_id"] == sample_user.id
    assert "id" in data


def test_get_projects(client, sample_project):
    response = client.get("/projects/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == sample_project.id


def test_get_project(client, sample_project):
    response = client.get(f"/projects/{sample_project.id}")

    assert response.status_code == 200
    assert response.json()["name"] == sample_project.name


def test_get_project_tasks(client, sample_project, sample_task):
    response = client.get(
        f"/projects/{sample_project.id}/tasks"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == sample_task.id


def test_update_project(client, sample_project):
    update_data = {
        "name": "Updated Project",
        "status": "completed",
    }

    response = client.patch(
        f"/projects/{sample_project.id}",
        json=update_data,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Updated Project"
    assert data["status"] == "completed"


def test_delete_project(client, sample_project):
    response = client.delete(
        f"/projects/{sample_project.id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/projects/{sample_project.id}"
    )

    assert get_response.status_code == 404


# CATEGORY TESTS

def test_create_category(client):
    category_data = {
        "name": "Backend",
        "description": "Backend development tasks",
    }

    response = client.post(
        "/categories/",
        json=category_data,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == category_data["name"]
    assert data["description"] == category_data["description"]
    assert "id" in data


def test_get_categories(client, sample_category):
    response = client.get("/categories/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == sample_category.id


def test_get_category(client, sample_category):
    response = client.get(
        f"/categories/{sample_category.id}"
    )

    assert response.status_code == 200
    assert response.json()["name"] == sample_category.name


def test_update_category(client, sample_category):
    update_data = {
        "name": "Frontend",
        "description": "Frontend development tasks",
    }

    response = client.patch(
        f"/categories/{sample_category.id}",
        json=update_data,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Frontend"
    assert data["description"] == update_data["description"]


def test_delete_category(client, sample_category):
    response = client.delete(
        f"/categories/{sample_category.id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/categories/{sample_category.id}"
    )

    assert get_response.status_code == 404


# TASK TESTS

def test_create_task(
    client,
    sample_project,
    sample_user,
    sample_category,
):
    task_data = {
        "title": "Learn pytest",
        "description": "Practise API testing",
        "priority": "high",
        "status": "pending",
        "project_id": sample_project.id,
        "assigned_to": sample_user.id,
        "category_ids": [sample_category.id],
    }

    response = client.post("/tasks/", json=task_data)

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == task_data["title"]
    assert data["priority"] == "high"
    assert data["status"] == "pending"
    assert data["project_id"] == sample_project.id
    assert data["assigned_to"] == sample_user.id
    assert len(data["categories"]) == 1
    assert data["categories"][0]["id"] == sample_category.id


def test_get_tasks(client, sample_task):
    response = client.get("/tasks/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == sample_task.id


def test_get_task(client, sample_task):
    response = client.get(
        f"/tasks/{sample_task.id}"
    )

    assert response.status_code == 200
    assert response.json()["title"] == sample_task.title


def test_filter_tasks_by_project(client, sample_task, sample_project):
    response = client.get(
        f"/tasks/?project_id={sample_project.id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["project_id"] == sample_project.id


def test_filter_tasks_by_assignee(client, sample_task, sample_user):
    response = client.get(
        f"/tasks/?assigned_to={sample_user.id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["assigned_to"] == sample_user.id


def test_filter_tasks_by_priority(client, sample_task):
    response = client.get("/tasks/?priority=high")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["priority"] == "high"


def test_filter_tasks_by_status(client, sample_task):
    response = client.get("/tasks/?status=pending")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["status"] == "pending"


def test_update_task(client, sample_task):
    update_data = {
        "title": "Updated Task",
        "priority": "low",
        "status": "in_progress",
    }

    response = client.patch(
        f"/tasks/{sample_task.id}",
        json=update_data,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Updated Task"
    assert data["priority"] == "low"
    assert data["status"] == "in_progress"


def test_delete_task(client, sample_task):
    response = client.delete(
        f"/tasks/{sample_task.id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/tasks/{sample_task.id}"
    )

    assert get_response.status_code == 404


# TASK-CATEGORY RELATIONSHIP TESTS

def test_get_task_categories(
    client,
    sample_task,
    sample_category,
    db_session,
):
    sample_task.categories.append(sample_category)
    db_session.flush()

    response = client.get(
        f"/tasks/{sample_task.id}/categories"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == sample_category.id


def test_assign_category(
    client,
    sample_task,
    sample_category,
):
    response = client.post(
        f"/tasks/{sample_task.id}/categories/{sample_category.id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["categories"]) == 1
    assert data["categories"][0]["id"] == sample_category.id


def test_remove_category(
    client,
    sample_task,
    sample_category,
    db_session,
):
    sample_task.categories.append(sample_category)
    db_session.flush()

    response = client.delete(
        f"/tasks/{sample_task.id}/categories/{sample_category.id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["categories"] == []


    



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


