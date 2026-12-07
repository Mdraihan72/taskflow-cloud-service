"""Application/service layer.

Coordinates the domain model, the scheduler and the read cache behind a small,
testable API. Keeping this logic out of the HTTP handler means the same code
can be driven by tests, a CLI, or any transport.
"""
from __future__ import annotations

import logging

from .cache import LRUCache
from .models import Priority, Task
from .scheduler import PriorityScheduler

log = logging.getLogger("taskflow.service")


class TaskService:
    def __init__(self, cache_capacity: int = 256) -> None:
        self._scheduler = PriorityScheduler()
        self._cache = LRUCache(capacity=cache_capacity)

    def create_task(self, title: str, priority: str = "medium", description: str = "") -> dict:
        task = Task(title=title, priority=Priority.from_str(priority), description=description)
        self._scheduler.add(task)
        self._cache.put(task.id, task.to_dict())
        log.info("Created %r", task)
        return task.to_dict()

    def list_tasks(self) -> list:
        return [t.to_dict() for t in self._scheduler.all_tasks()]

    def get_task(self, task_id: str) -> "dict | None":
        cached = self._cache.get(task_id)
        if cached is not None:
            return cached
        task = self._scheduler.get(task_id)
        return task.to_dict() if task else None

    def next_task(self) -> "dict | None":
        task = self._scheduler.peek()
        return task.to_dict() if task else None

    def complete_task(self, task_id: str) -> "dict | None":
        task = self._scheduler.get(task_id)
        if task is None:
            return None
        task.complete()
        self._cache.put(task.id, task.to_dict())
        log.info("Completed %r", task)
        return task.to_dict()

    def stats(self) -> dict:
        return {"active_tasks": len(self._scheduler), "cache": self._cache.stats()}

    def health(self) -> dict:
        return {"status": "ok", "service": "taskflow", "active_tasks": len(self._scheduler)}
