#!/usr/bin/env python3

from __future__ import annotations

from datetime import datetime, date

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    CheckConstraint,
    Date,
    func,
    PrimaryKeyConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    username: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # One user can own multiple projects
    projects: Mapped[list["Projects"]] = relationship(
        back_populates="owner",
        passive_deletes=True,
    )

    # One user can be assigned multiple tasks
    assigned_tasks: Mapped[list["Tasks"]] = relationship(
        back_populates="assignee",
        passive_deletes=True,
    )


class Projects(Base):
    __tablename__ = "projects"

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'completed', 'archived')",
            name="projects_status_check",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    owner_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        server_default="active",
        nullable=False,
    )

    # Each project belongs to zero or one user
    owner: Mapped["Users | None"] = relationship(
        back_populates="projects",
    )

    # One project can contain multiple tasks
    tasks: Mapped[list["Tasks"]] = relationship(
        back_populates="project",
        passive_deletes=True,
    )


class TaskCategory(Base):
    __tablename__ = "task_categories"

    __table_args__ = (
        PrimaryKeyConstraint(
            "task_id",
            "category_id",
            name="task_categories_pkey",
        ),
    )

    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id", ondelete="CASCADE"),
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"),
    )


class Tasks(Base):
    __tablename__ = "tasks"

    __table_args__ = (
        CheckConstraint(
            "priority IN ('low', 'medium', 'high')",
            name="tasks_priority_check",
        ),
        CheckConstraint(
            "status IN ('pending', 'in_progress', 'completed')",
            name="tasks_status_check",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    project_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=True,
    )

    assigned_to: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    priority: Mapped[str] = mapped_column(
        String(10),
        server_default="medium",
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        server_default="pending",
        nullable=False,
    )

    due_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Each task belongs to zero or one project
    project: Mapped["Projects | None"] = relationship(
        back_populates="tasks",
    )

    # Each task is assigned to zero or one user
    assignee: Mapped["Users | None"] = relationship(
        back_populates="assigned_tasks",
    )

    # Many-to-many relationship with categories
    categories: Mapped[list["Categories"]] = relationship(
        secondary=TaskCategory.__table__,
        back_populates="tasks",
    )


class Categories(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # One category can belong to multiple tasks
    tasks: Mapped[list["Tasks"]] = relationship(
        secondary=TaskCategory.__table__,
        back_populates="categories",
    )
