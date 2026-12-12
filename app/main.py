#!/usr/bin/env python3

from fastapi import FastAPI
from typing import Literal, Annotated
from fastapi import HTTPException, status, Response, Depends
from datetime import datetime, date, time
from .schemas import TaskBase, TaskCreate, TaskResponse, TaskUpdate
from . import models
from .database import Base, engine, get_db
from sqlalchemy import select
from sqlalchemy.orm import Session

"""The dot (.) means:
Look for the module inside the same package as this file.

This is an important Python concept you'll encounter frequently when building larger applications."""
Base.metadata.create_all(bind=engine)

app = FastAPI()



@app.get("/")
def home():
    return {"message":"Hello World"}

@app.get("/tasks/list", response_model=list[TaskResponse])
def whole_list(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Tasks))
    tasks = result.scalars().all()
    return tasks

@app.post("/tasks/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate, db: Annotated[Session, Depends(get_db)]):
    new_task = models.Tasks(**task.model_dump())
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def task_list(task_id: int, db: Annotated[Session, Depends(get_db)]):
    result = db.execute(select(models.Tasks).where(models.Tasks.id == task_id))
    task = result.scalar_one_or_none()
    if task:
        return task
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int,task_update: TaskUpdate, db: Annotated[Session, Depends(get_db)],):
  
  db_task = db.get(models.Tasks, task_id)
  if not db_task:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
    )

  
  update_data = task_update.model_dump(exclude_unset=True)
  if not update_data:
      raise HTTPException(
          status_code=status.HTTP_400_BAD_REQUEST, detail="No changes mentioned"
      )

  
  for key, value in update_data.items():
    setattr(db_task, key, value)

  
  db.commit()
  db.refresh(db_task)
  return db_task

@app.delete("/tasks/{task_id}",status_code=204)
def task_delete(
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
):
  
  db_task = db.get(models.Tasks, task_id)
  if not db_task:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
    )

  db.delete(db_task)  
  db.commit()
  return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.get("/tasks/priority/{priority_level}",response_model=list[TaskResponse])
def priority_list(
    priority_level: Literal['low','medium','high'],
    db: Annotated[Session, Depends(get_db)],
):
  
  result = db.execute(select(models.Tasks).where(models.Tasks.priority == priority_level))
  task = result.scalars().all() 
  return task

@app.get("/tasks/status/{status_level}",response_model=list[TaskResponse])
def status_list(
    status_level: Literal['pending', 'in_progress', 'completed'],
    db: Annotated[Session, Depends(get_db)],
):
  
  result = db.execute(select(models.Tasks).where(models.Tasks.status == status_level))
  task = result.scalars().all() 
  return task
