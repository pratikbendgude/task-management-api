#!/usr/bin/env python3

from fastapi import FastAPI
from typing import Literal
from fastapi import HTTPException, status, Response
from datetime import datetime, date, time
from .schemas import TaskBase, TaskCreate, TaskResponse, TaskUpdate
"""The dot (.) means:
Look for the module inside the same package as this file.

This is an important Python concept you'll encounter frequently when building larger applications."""

app = FastAPI()

data = [
  {
    "id": 1,
    "title": "Complete FastAPI tutorial",
    "description": "Learn routing, dependencies and request validation",
    "priority": "high",
    "status": "pending",
    "created_at": "2026-12-06T10:00:00",
    "due_date": "2026-12-10"
  },
  {
    "id": 2,
    "title": "Revise SQL joins",
    "description": "Practise INNER JOIN, LEFT JOIN and subqueries",
    "priority": "medium",
    "status": "in_progress",
    "created_at": "2026-12-06T11:30:00",
    "due_date": "2026-12-08"
  },
  {
    "id": 3,
    "title": "Complete LeetCode problems",
    "description": "Solve two array problems and one string problem",
    "priority": "high",
    "status": "completed",
    "created_at": "2026-12-05T09:00:00",
    "due_date": "2026-12-06"
  },
  {
    "id": 4,
    "title": "Read a technical article",
    "description": "Explore Docker fundamentals",
    "priority": "low",
    "status": "pending",
    "created_at": "2026-12-06T14:00:00",
    "due_date": "2026-12-09"
  },
  {
    "id": 5,
    "title": "Prepare hackathon project",
    "description": "Discuss backend architecture and API requirements with teammates",
    "priority": "high",
    "status": "in_progress",
    "created_at": "2026-12-04T16:00:00",
    "due_date": "2026-12-12"
  }
]

@app.get("/")
def home():
    return {"message":"Hello World"}

@app.get("/tasks/list")
def whole_list():
    return data

@app.post("/tasks/",response_model=TaskResponse,status_code=201)
def create_task(task: TaskCreate):
    #This converts the Pydantic object into a Python dictionary.
    new_task = task.model_dump()
    new_task["id"] = max((task["id"] for task in data), default=0)+1
    new_task["created_at"] = datetime.now()
    data.append(new_task)
    return new_task


@app.get("/tasks/{task_id}",response_model=TaskResponse)
def task_list(task_id: int):
    task = next((t for t in data if t["id"] == task_id), None)
    if task:
        return task
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

@app.patch("/tasks/{task_id}",response_model=TaskResponse)
def task_update(task_id:int , task_update: TaskUpdate):
    # Find the exact task in the list using next() (returns None if not found)
    task = next((t for t in data if t["id"] == task_id), None)
    if task:
        changes = task_update.model_dump(exclude_unset=True)
        if changes:
            task.update(changes)
            return task
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="No changes mentioned")
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

@app.delete("/tasks/{task_id}",status_code=204)
def task_delete(task_id: int):
    task = next((t for t in data if t["id"] == task_id), None)
    if task:
        data.remove(task)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

@app.get("/tasks/priority/{priority_level}")
def priority_list(priority_level: Literal['low','medium','high']):
    result = [i for i in data if i["priority"] == priority_level]
    return result

@app.get("/tasks/status/{status_level}")
def status_list(status_level: Literal['pending', 'in_progress', 'completed']):
    result = [i for i in data if i["status"] == status_level]
    return result