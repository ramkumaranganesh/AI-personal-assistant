"""
Task model for managing user tasks with reminders.
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, Enum, Integer
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
import uuid
import enum

from app.database import Base


class TaskStatus(str, enum.Enum):
    """Task status enumeration."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(str, enum.Enum):
    """Task priority enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Task(Base):
    """
    Task model for storing user tasks.

    Attributes:
        id: Unique task identifier
        user_id: Foreign key to user who owns the task
        title: Task title
        description: Detailed task description
        status: Current status (todo, in_progress, completed, cancelled)
        priority: Task priority (low, medium, high, urgent)
        due_date: Optional due date
        reminder_time: Optional reminder datetime
        tags: Array of tags for categorization
        is_recurring: Whether task repeats
        recurrence_pattern: Pattern for recurring tasks (e.g., "daily", "weekly")
        completed_at: Timestamp when task was completed
        created_at: Task creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False, index=True)
    priority = Column(Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False, index=True)

    due_date = Column(DateTime(timezone=True), nullable=True, index=True)
    reminder_time = Column(DateTime(timezone=True), nullable=True, index=True)

    tags = Column(ARRAY(String), default=list, nullable=False)

    is_recurring = Column(Boolean, default=False, nullable=False)
    recurrence_pattern = Column(String(50), nullable=True)  # e.g., "daily", "weekly", "monthly"

    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="tasks")

    def __repr__(self):
        return f"<Task {self.id}: {self.title}>"
