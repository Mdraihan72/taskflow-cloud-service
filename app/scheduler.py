"""Priority scheduler backed by a binary min-heap.

`heapq` gives O(log n) insertion and O(log n) extraction of the most urgent
task. Completed/removed tasks are handled with lazy deletion so we never pay to
search the heap. A lock makes the structure safe to share across the threads of
the HTTP server (a small taste of "live service" concerns).
"""
from __future__ import annotations

import heapq
import threading

from .models import Status, Task


class PriorityScheduler:
    def __init__(self) -> None:
        self._heap: list = []          # (priority_value, seq, task_id)
        self._tasks: dict = {}         # task_id -> Task
        self._lock = threading.Lock()

    def add(self, task: Task) -> Task:
        with self._lock:
            self._tasks[task.id] = task
            heapq.heappush(self._heap, (task.priority.value, task.seq, task.id))
        return task

    def peek(self) -> "Task | None":
        """Return the most urgent active task without removing it."""
        with self._lock:
            self._drop_stale()
            if not self._heap:
                return None
            return self._tasks.get(self._heap[0][2])

    def pop(self) -> "Task | None":
        """Remove and return the most urgent active task."""
        with self._lock:
            self._drop_stale()
            if not self._heap:
                return None
            _, _, task_id = heapq.heappop(self._heap)
            return self._tasks.pop(task_id, None)

    def get(self, task_id: str) -> "Task | None":
        with self._lock:
            return self._tasks.get(task_id)

    def all_tasks(self) -> list:
        with self._lock:
            return sorted(self._tasks.values(), key=lambda t: (t.priority.value, t.seq))

    def _drop_stale(self) -> None:
        # Skip heap entries whose task was removed or already completed.
        while self._heap:
            task_id = self._heap[0][2]
            task = self._tasks.get(task_id)
            if task is None or task.status is Status.DONE:
                heapq.heappop(self._heap)
            else:
                break

    def __len__(self) -> int:
        with self._lock:
            return sum(1 for t in self._tasks.values() if t.status is not Status.DONE)
