"""Background task manager for async processing."""
import asyncio
import logging
from typing import Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """Task status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class BackgroundTask:
    """Background task data class."""
    task_id: str
    name: str
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Any] = None
    error: Optional[str] = None


class BackgroundTaskManager:
    """Manager for background tasks."""

    def __init__(self):
        """Initialize task manager."""
        self.tasks: dict[str, BackgroundTask] = {}

    def create_task(self, task_id: str, name: str) -> BackgroundTask:
        """Create new background task."""
        task = BackgroundTask(
            task_id=task_id,
            name=name,
            status=TaskStatus.PENDING,
            created_at=datetime.utcnow(),
        )
        self.tasks[task_id] = task
        logger.info(f"Created background task: {task_id} - {name}")
        return task

    async def run_task(
        self,
        task_id: str,
        func: Callable,
        *args,
        **kwargs,
    ) -> Any:
        """Run task asynchronously."""
        task = self.tasks.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        task.status = TaskStatus.RUNNING
        task.started_at = datetime.utcnow()

        try:
            logger.info(f"Starting task: {task_id}")
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)

            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.utcnow()
            task.result = result

            logger.info(f"Completed task: {task_id}")
            return result

        except Exception as e:
            task.status = TaskStatus.FAILED
            task.completed_at = datetime.utcnow()
            task.error = str(e)
            logger.error(f"Task {task_id} failed: {e}")
            raise

    def get_task(self, task_id: str) -> Optional[BackgroundTask]:
        """Get task by ID."""
        return self.tasks.get(task_id)

    def list_tasks(self) -> list[BackgroundTask]:
        """List all tasks."""
        return list(self.tasks.values())

    def clear_completed(self) -> int:
        """Clear completed tasks."""
        completed = [tid for tid, t in self.tasks.items() if t.status == TaskStatus.COMPLETED]
        for tid in completed:
            del self.tasks[tid]
        return len(completed)


task_manager = BackgroundTaskManager()