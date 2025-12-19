"""
Task reminder scheduler using APScheduler.
Handles scheduling and triggering of task reminders.
"""

from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.models.task import Task, TaskStatus
from app.database import AsyncSessionLocal

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = AsyncIOScheduler()


async def send_task_reminder(task_id: str):
    """
    Send a reminder notification for a task.

    Args:
        task_id: UUID of the task

    Note:
        In production, this would integrate with email/push notification services.
        For now, it logs the reminder.
    """
    async with AsyncSessionLocal() as db:
        query = select(Task).where(Task.id == task_id)
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if task:
            logger.info(f"⏰ Reminder: Task '{task.title}' is due soon!")
            logger.info(f"   Task ID: {task.id}")
            logger.info(f"   Due Date: {task.due_date}")
            logger.info(f"   Status: {task.status}")

            # TODO: Integrate with notification service
            # - Send email via email service
            # - Send push notification via WebSocket
            # - Send SMS via Twilio (optional)

            print(f"\n🔔 REMINDER: {task.title}")
            print(f"   Due: {task.due_date}")
            print(f"   Priority: {task.priority}\n")


def schedule_task_reminder(task_id: str, reminder_time: datetime):
    """
    Schedule a reminder for a task.

    Args:
        task_id: UUID of the task
        reminder_time: When to send the reminder
    """
    try:
        job_id = f"task_reminder_{task_id}"

        # Remove existing job if it exists
        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)

        # Schedule new job
        scheduler.add_job(
            send_task_reminder,
            trigger=DateTrigger(run_date=reminder_time),
            args=[str(task_id)],
            id=job_id,
            replace_existing=True
        )

        logger.info(f"Scheduled reminder for task {task_id} at {reminder_time}")

    except Exception as e:
        logger.error(f"Failed to schedule reminder for task {task_id}: {e}")


def cancel_task_reminder(task_id: str):
    """
    Cancel a scheduled reminder for a task.

    Args:
        task_id: UUID of the task
    """
    try:
        job_id = f"task_reminder_{task_id}"

        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)
            logger.info(f"Cancelled reminder for task {task_id}")

    except Exception as e:
        logger.error(f"Failed to cancel reminder for task {task_id}: {e}")


async def check_upcoming_reminders():
    """
    Periodic task to check for upcoming reminders.
    Reschedules any reminders that may have been missed due to restart.
    """
    async with AsyncSessionLocal() as db:
        now = datetime.utcnow()

        # Find tasks with reminders that haven't been completed
        query = select(Task).where(
            and_(
                Task.reminder_time.isnot(None),
                Task.reminder_time > now,
                Task.status != TaskStatus.COMPLETED,
                Task.status != TaskStatus.CANCELLED
            )
        )

        result = await db.execute(query)
        tasks = result.scalars().all()

        for task in tasks:
            schedule_task_reminder(task.id, task.reminder_time)

        logger.info(f"Rescheduled {len(tasks)} upcoming reminders")


def start_scheduler():
    """Start the APScheduler."""
    if not scheduler.running:
        scheduler.start()
        logger.info("✅ APScheduler started")

        # Schedule periodic check for upcoming reminders (every hour)
        scheduler.add_job(
            check_upcoming_reminders,
            'interval',
            hours=1,
            id='check_reminders',
            replace_existing=True
        )


def stop_scheduler():
    """Stop the APScheduler."""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("⏹️  APScheduler stopped")
