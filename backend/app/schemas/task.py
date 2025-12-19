"""
Pydantic schemas for Task API.
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, validator

from app.models.task import TaskStatus, TaskPriority


class TaskBase(BaseModel):
    """Base schema for task with common attributes."""
    title: str = Field(..., min_length=1, max_length=255, description="Task title")
    description: Optional[str] = Field(None, description="Detailed task description")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Task status")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority")
    due_date: Optional[datetime] = Field(None, description="Task due date")
    reminder_time: Optional[datetime] = Field(None, description="Reminder notification time")
    tags: List[str] = Field(default_factory=list, description="Task tags for categorization")
    is_recurring: bool = Field(default=False, description="Whether task is recurring")
    recurrence_pattern: Optional[str] = Field(None, description="Recurrence pattern (daily, weekly, monthly)")


class TaskCreate(TaskBase):
    """Schema for creating a new task."""

    @validator('reminder_time')
    def reminder_before_due_date(cls, v, values):
        """Ensure reminder time is before due date if both are set."""
        if v and 'due_date' in values and values['due_date']:
            if v > values['due_date']:
                raise ValueError('Reminder time must be before due date')
        return v


class TaskUpdate(BaseModel):
    """Schema for updating an existing task. All fields are optional."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None
    reminder_time: Optional[datetime] = None
    tags: Optional[List[str]] = None
    is_recurring: Optional[bool] = None
    recurrence_pattern: Optional[str] = None


class TaskResponse(TaskBase):
    """Schema for task responses, includes all database fields."""
    id: UUID
    user_id: UUID
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    """Schema for paginated task list response."""
    tasks: List[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class TaskStatusUpdate(BaseModel):
    """Schema for updating only task status."""
    status: TaskStatus


class TaskFilters(BaseModel):
    """Schema for task filtering parameters."""
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    tags: Optional[List[str]] = None
    due_date_from: Optional[datetime] = None
    due_date_to: Optional[datetime] = None
    search: Optional[str] = Field(None, description="Search in title and description")


class TaskSortBy(str):
    """Allowed sort fields for tasks."""
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"
    DUE_DATE = "due_date"
    PRIORITY = "priority"
    TITLE = "title"
