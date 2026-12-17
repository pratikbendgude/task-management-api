#!/usr/bin/env python3
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db


app = FastAPI(title="Task Management API")


# Helper functions

def get_or_404(db: Session, model, item_id: int):
    """Retrieve a database record or return 404."""
    item = db.get(model, item_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail=f"{model.__name__} with ID {item_id} not found",
        )

    return item


def get_categories(db: Session, category_ids: list[int]):
    """Retrieve categories using their IDs."""
    if not category_ids:
        return []

    statement = select(models.Categories).where(
        models.Categories.id.in_(category_ids)
    )

    return list(db.scalars(statement).all())


# Home

@app.get("/")
def home():
    return {"message": "Task Management API is running"}


# PROJECTS


@app.get("/projects/", response_model=list[schemas.ProjectResponse])
def get_projects(
    owner_id: int | None = None,
    db: Session = Depends(get_db),
):
    statement = select(models.Projects)

    if owner_id is not None:
        statement = statement.where(
            models.Projects.owner_id == owner_id
        )

    return db.scalars(statement).all()


@app.post(
    "/projects/",
    response_model=schemas.ProjectResponse,
    status_code=201,
)
def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db),
):
    new_project = models.Projects(**project.model_dump())

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project


@app.get(
    "/projects/{project_id}",
    response_model=schemas.ProjectResponse,
)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
):
    return get_or_404(db, models.Projects, project_id)


@app.get(
    "/projects/{project_id}/tasks",
    response_model=list[schemas.TaskResponse],
)
def get_project_tasks(
    project_id: int,
    db: Session = Depends(get_db),
):
    get_or_404(db, models.Projects, project_id)

    statement = select(models.Tasks).where(
        models.Tasks.project_id == project_id
    )

    return db.scalars(statement).all()


@app.patch(
    "/projects/{project_id}",
    response_model=schemas.ProjectResponse,
)
def update_project(
    project_id: int,
    project_update: schemas.ProjectUpdate,
    db: Session = Depends(get_db),
):
    project = get_or_404(db, models.Projects, project_id)

    update_data = project_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(project, key, value)

    db.commit()
    db.refresh(project)

    return project


@app.delete("/projects/{project_id}", status_code=204)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
):
    project = get_or_404(db, models.Projects, project_id)

    db.delete(project)
    db.commit()

    return Response(status_code=204)


# CATEGORIES

@app.get("/categories/", response_model=list[schemas.CategoryResponse])
def get_categories_list(db: Session = Depends(get_db)):
    statement = select(models.Categories)

    return db.scalars(statement).all()


@app.post(
    "/categories/",
    response_model=schemas.CategoryResponse,
    status_code=201,
)
def create_category(
    category: schemas.CategoryCreate,
    db: Session = Depends(get_db),
):
    new_category = models.Categories(**category.model_dump())

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category


@app.get(
    "/categories/{category_id}",
    response_model=schemas.CategoryResponse,
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    return get_or_404(db, models.Categories, category_id)


@app.patch(
    "/categories/{category_id}",
    response_model=schemas.CategoryResponse,
)
def update_category(
    category_id: int,
    category_update: schemas.CategoryUpdate,
    db: Session = Depends(get_db),
):
    category = get_or_404(db, models.Categories, category_id)

    update_data = category_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(category, key, value)

    db.commit()
    db.refresh(category)

    return category


@app.delete("/categories/{category_id}", status_code=204)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    category = get_or_404(db, models.Categories, category_id)

    db.delete(category)
    db.commit()

    return Response(status_code=204)


# TASKS

@app.get("/tasks/", response_model=list[schemas.TaskResponse])
def get_tasks(
    project_id: int | None = None,
    assigned_to: int | None = None,
    priority: Literal["low", "medium", "high"] | None = None,
    status: Literal["pending", "in_progress", "completed"] | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    statement = select(models.Tasks)

    if project_id is not None:
        statement = statement.where(
            models.Tasks.project_id == project_id
        )

    if assigned_to is not None:
        statement = statement.where(
            models.Tasks.assigned_to == assigned_to
        )

    if priority is not None:
        statement = statement.where(
            models.Tasks.priority == priority
        )

    if status is not None:
        statement = statement.where(
            models.Tasks.status == status
        )

    statement = statement.offset(skip).limit(limit)

    return db.scalars(statement).all()


@app.post(
    "/tasks/",
    response_model=schemas.TaskResponse,
    status_code=201,
)
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db),
):
    task_data = task.model_dump()

    # Extract category IDs separately because they are
    # handled through the many-to-many relationship.
    category_ids = task_data.pop("category_ids", [])

    new_task = models.Tasks(**task_data)

    new_task.categories = get_categories(db, category_ids)

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@app.get(
    "/tasks/{task_id}",
    response_model=schemas.TaskResponse,
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
):
    return get_or_404(db, models.Tasks, task_id)


@app.patch(
    "/tasks/{task_id}",
    response_model=schemas.TaskResponse,
)
def update_task(
    task_id: int,
    task_update: schemas.TaskUpdate,
    db: Session = Depends(get_db),
):
    task = get_or_404(db, models.Tasks, task_id)

    update_data = task_update.model_dump(exclude_unset=True)

    # Handle category assignments separately.
    if "category_ids" in update_data:
        category_ids = update_data.pop("category_ids")
        task.categories = get_categories(db, category_ids)

    for key, value in update_data.items():
        setattr(task, key, value)

    task.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(task)

    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
):
    task = get_or_404(db, models.Tasks, task_id)

    db.delete(task)
    db.commit()

    return Response(status_code=204)


# TASK-CATEGORY ASSIGNMENTS

@app.get(
    "/tasks/{task_id}/categories",
    response_model=list[schemas.CategoryResponse],
)
def get_task_categories(
    task_id: int,
    db: Session = Depends(get_db),
):
    task = get_or_404(db, models.Tasks, task_id)

    return task.categories


@app.post(
    "/tasks/{task_id}/categories/{category_id}",
    response_model=schemas.TaskResponse,
)
def assign_category(
    task_id: int,
    category_id: int,
    db: Session = Depends(get_db),
):
    task = get_or_404(db, models.Tasks, task_id)
    category = get_or_404(db, models.Categories, category_id)

    if category not in task.categories:
        task.categories.append(category)

    db.commit()
    db.refresh(task)

    return task


@app.delete(
    "/tasks/{task_id}/categories/{category_id}",
    response_model=schemas.TaskResponse,
)
def remove_category(
    task_id: int,
    category_id: int,
    db: Session = Depends(get_db),
):
    task = get_or_404(db, models.Tasks, task_id)
    category = get_or_404(db, models.Categories, category_id)

    if category in task.categories:
        task.categories.remove(category)

    db.commit()
    db.refresh(task)

    return task
