"""
Unit tests for Task Management API endpoints.
"""

import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_create_task(client: AsyncClient, auth_headers: dict):
    """Test creating a new task."""
    task_data = {
        "title": "Test Task",
        "description": "This is a test task",
        "priority": "high",
        "status": "todo",
        "tags": ["test", "urgent"],
        "due_date": (datetime.utcnow() + timedelta(days=7)).isoformat(),
    }

    response = await client.post("/api/v1/tasks", json=task_data, headers=auth_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["priority"] == task_data["priority"]
    assert data["status"] == task_data["status"]
    assert "id" in data
    assert "user_id" in data


@pytest.mark.asyncio
async def test_get_tasks(client: AsyncClient, auth_headers: dict):
    """Test retrieving tasks list."""
    response = await client.get("/api/v1/tasks", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert "tasks" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert "total_pages" in data
    assert isinstance(data["tasks"], list)


@pytest.mark.asyncio
async def test_get_tasks_with_filters(client: AsyncClient, auth_headers: dict):
    """Test retrieving tasks with filters."""
    # Create a test task first
    task_data = {
        "title": "Filtered Task",
        "priority": "urgent",
        "status": "in_progress",
        "tags": ["filtered"],
    }
    await client.post("/api/v1/tasks", json=task_data, headers=auth_headers)

    # Test filtering by priority
    response = await client.get(
        "/api/v1/tasks?priority=urgent",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    for task in data["tasks"]:
        assert task["priority"] == "urgent"


@pytest.mark.asyncio
async def test_get_task_by_id(client: AsyncClient, auth_headers: dict):
    """Test retrieving a specific task by ID."""
    # Create a task first
    task_data = {"title": "Specific Task", "priority": "medium"}
    create_response = await client.post(
        "/api/v1/tasks", json=task_data, headers=auth_headers
    )
    task_id = create_response.json()["id"]

    # Get the task
    response = await client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == task_data["title"]


@pytest.mark.asyncio
async def test_update_task(client: AsyncClient, auth_headers: dict):
    """Test updating a task."""
    # Create a task first
    task_data = {"title": "Original Title", "priority": "low"}
    create_response = await client.post(
        "/api/v1/tasks", json=task_data, headers=auth_headers
    )
    task_id = create_response.json()["id"]

    # Update the task
    update_data = {"title": "Updated Title", "priority": "high"}
    response = await client.put(
        f"/api/v1/tasks/{task_id}", json=update_data, headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == update_data["title"]
    assert data["priority"] == update_data["priority"]


@pytest.mark.asyncio
async def test_update_task_status(client: AsyncClient, auth_headers: dict):
    """Test updating only task status."""
    # Create a task first
    task_data = {"title": "Status Test Task"}
    create_response = await client.post(
        "/api/v1/tasks", json=task_data, headers=auth_headers
    )
    task_id = create_response.json()["id"]

    # Update status to completed
    response = await client.patch(
        f"/api/v1/tasks/{task_id}/status",
        json={"status": "completed"},
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["completed_at"] is not None


@pytest.mark.asyncio
async def test_delete_task(client: AsyncClient, auth_headers: dict):
    """Test deleting a task."""
    # Create a task first
    task_data = {"title": "Task to Delete"}
    create_response = await client.post(
        "/api/v1/tasks", json=task_data, headers=auth_headers
    )
    task_id = create_response.json()["id"]

    # Delete the task
    response = await client.delete(f"/api/v1/tasks/{task_id}", headers=auth_headers)

    assert response.status_code == 204

    # Verify task is deleted
    get_response = await client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_get_calendar_tasks(client: AsyncClient, auth_headers: dict):
    """Test retrieving calendar tasks."""
    # Create tasks with due dates
    start_date = datetime.utcnow()
    end_date = start_date + timedelta(days=30)

    task_data = {
        "title": "Calendar Task",
        "due_date": (start_date + timedelta(days=15)).isoformat(),
    }
    await client.post("/api/v1/tasks", json=task_data, headers=auth_headers)

    # Get calendar tasks
    response = await client.get(
        f"/api/v1/tasks/calendar?start_date={start_date.isoformat()}&end_date={end_date.isoformat()}",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_task_pagination(client: AsyncClient, auth_headers: dict):
    """Test task list pagination."""
    # Create multiple tasks
    for i in range(5):
        await client.post(
            "/api/v1/tasks",
            json={"title": f"Task {i}"},
            headers=auth_headers
        )

    # Get first page
    response = await client.get(
        "/api/v1/tasks?page=1&page_size=2",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert len(data["tasks"]) <= 2


@pytest.mark.asyncio
async def test_task_sorting(client: AsyncClient, auth_headers: dict):
    """Test task list sorting."""
    response = await client.get(
        "/api/v1/tasks?sort_by=title&sort_order=asc",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    tasks = data["tasks"]

    # Verify tasks are sorted by title
    if len(tasks) > 1:
        for i in range(len(tasks) - 1):
            assert tasks[i]["title"] <= tasks[i + 1]["title"]


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient):
    """Test that task endpoints require authentication."""
    response = await client.get("/api/v1/tasks")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_task_with_reminder(client: AsyncClient, auth_headers: dict):
    """Test creating a task with reminder."""
    task_data = {
        "title": "Task with Reminder",
        "due_date": (datetime.utcnow() + timedelta(days=7)).isoformat(),
        "reminder_time": (datetime.utcnow() + timedelta(days=6)).isoformat(),
    }

    response = await client.post("/api/v1/tasks", json=task_data, headers=auth_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["reminder_time"] is not None


@pytest.mark.asyncio
async def test_recurring_task(client: AsyncClient, auth_headers: dict):
    """Test creating a recurring task."""
    task_data = {
        "title": "Recurring Task",
        "is_recurring": True,
        "recurrence_pattern": "daily",
    }

    response = await client.post("/api/v1/tasks", json=task_data, headers=auth_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["is_recurring"] is True
    assert data["recurrence_pattern"] == "daily"
