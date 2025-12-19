"""
Task management API endpoints.
Provides CRUD operations, filtering, sorting, and pagination for tasks.
"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.user import User
from app.models.task import Task, TaskStatus, TaskPriority
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskListResponse,
    TaskStatusUpdate,
    TaskFilters,
)
from app.api.v1.auth import get_current_user
from app.services.scheduler import schedule_task_reminder, cancel_task_reminder

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new task for the current user.

    Args:
        task_data: Task creation data
        current_user: Authenticated user
        db: Database session

    Returns:
        Created task
    """
    # Create task instance
    task = Task(
        user_id=current_user.id,
        **task_data.model_dump()
    )

    db.add(task)
    await db.commit()
    await db.refresh(task)

    # Schedule reminder if set
    if task.reminder_time:
        schedule_task_reminder(task.id, task.reminder_time)

    return task


@router.get("", response_model=TaskListResponse)
async def get_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    tags: Optional[str] = Query(None, description="Filter by tags (comma-separated)"),
    due_date_from: Optional[datetime] = Query(None, description="Filter tasks due after this date"),
    due_date_to: Optional[datetime] = Query(None, description="Filter tasks due before this date"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    sort_by: str = Query("created_at", description="Sort field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated list of tasks with filtering and sorting.

    Args:
        page: Page number (1-indexed)
        page_size: Number of items per page
        status: Filter by task status
        priority: Filter by task priority
        tags: Filter by tags (comma-separated)
        due_date_from: Filter tasks due after this date
        due_date_to: Filter tasks due before this date
        search: Search query for title/description
        sort_by: Field to sort by
        sort_order: Sort order (asc/desc)
        current_user: Authenticated user
        db: Database session

    Returns:
        Paginated task list with metadata
    """
    # Build base query
    query = select(Task).where(Task.user_id == current_user.id)

    # Apply filters
    if status:
        query = query.where(Task.status == status)

    if priority:
        query = query.where(Task.priority == priority)

    if tags:
        tag_list = [tag.strip() for tag in tags.split(",")]
        query = query.where(Task.tags.overlap(tag_list))

    if due_date_from:
        query = query.where(Task.due_date >= due_date_from)

    if due_date_to:
        query = query.where(Task.due_date <= due_date_to)

    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                Task.title.ilike(search_pattern),
                Task.description.ilike(search_pattern)
            )
        )

    # Count total results
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Apply sorting
    sort_field = getattr(Task, sort_by, Task.created_at)
    if sort_order == "asc":
        query = query.order_by(sort_field.asc())
    else:
        query = query.order_by(sort_field.desc())

    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    # Execute query
    result = await db.execute(query)
    tasks = result.scalars().all()

    # Calculate total pages
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return TaskListResponse(
        tasks=tasks,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/calendar", response_model=List[TaskResponse])
async def get_calendar_tasks(
    start_date: datetime = Query(..., description="Calendar start date"),
    end_date: datetime = Query(..., description="Calendar end date"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get tasks for calendar view within a date range.

    Args:
        start_date: Start date for calendar view
        end_date: End date for calendar view
        current_user: Authenticated user
        db: Database session

    Returns:
        List of tasks with due dates in the specified range
    """
    query = select(Task).where(
        and_(
            Task.user_id == current_user.id,
            Task.due_date.isnot(None),
            Task.due_date >= start_date,
            Task.due_date <= end_date
        )
    ).order_by(Task.due_date.asc())

    result = await db.execute(query)
    tasks = result.scalars().all()

    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific task by ID.

    Args:
        task_id: Task UUID
        current_user: Authenticated user
        db: Database session

    Returns:
        Task details

    Raises:
        404: Task not found or doesn't belong to user
    """
    query = select(Task).where(
        and_(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a task.

    Args:
        task_id: Task UUID
        task_data: Updated task data
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated task

    Raises:
        404: Task not found or doesn't belong to user
    """
    query = select(Task).where(
        and_(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Update fields
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    # If status changed to completed, set completed_at
    if "status" in update_data and update_data["status"] == TaskStatus.COMPLETED:
        task.completed_at = datetime.utcnow()
        # Cancel reminder if task is completed
        cancel_task_reminder(task.id)
    elif "status" in update_data and update_data["status"] != TaskStatus.COMPLETED:
        task.completed_at = None

    # Update reminder if changed
    if "reminder_time" in update_data:
        if update_data["reminder_time"]:
            schedule_task_reminder(task.id, update_data["reminder_time"])
        else:
            cancel_task_reminder(task.id)

    await db.commit()
    await db.refresh(task)

    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
async def update_task_status(
    task_id: UUID,
    status_data: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update only the status of a task.

    Args:
        task_id: Task UUID
        status_data: New status
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated task

    Raises:
        404: Task not found or doesn't belong to user
    """
    query = select(Task).where(
        and_(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task.status = status_data.status

    # Update completed_at based on status
    if status_data.status == TaskStatus.COMPLETED:
        task.completed_at = datetime.utcnow()
        # Cancel reminder if task is completed
        cancel_task_reminder(task.id)
    else:
        task.completed_at = None

    await db.commit()
    await db.refresh(task)

    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a task.

    Args:
        task_id: Task UUID
        current_user: Authenticated user
        db: Database session

    Raises:
        404: Task not found or doesn't belong to user
    """
    query = select(Task).where(
        and_(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Cancel reminder if task is deleted
    cancel_task_reminder(task.id)

    await db.delete(task)
    await db.commit()
