#!/usr/bin/env python3

from typing import Literal
from datetime import datetime, date, time
from pydantic import BaseModel, ConfigDict, Field

class TaskBase(BaseModel):
    title: str = Field(min_length=1,max_length=150)
    description: str | None = None
    priority: Literal['low','medium','high'] = 'low'
    status: Literal['pending','in_progress','completed'] = 'pending'
    due_date: date | None = None


class TaskCreate(TaskBase):
    pass

class TaskUpdate(TaskBase):
    title: str = Field(default=None, min_length=1)    
    description: str | None = None
    priority: Literal['low','medium','high'] | None = None
    status: Literal['pending','in_progress','completed'] | None = None
    due_date: date | None = None

class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    due_date: date | None
