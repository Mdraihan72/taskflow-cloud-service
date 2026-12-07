"""Domain models for TaskFlow.

Demonstrates object-oriented design: encapsulation, enums for a closed set of
values, validation in the constructor, and behaviour (state transitions) living
on the object that owns the state.
"""
from __future__ import annotations

import itertools
import uuid
from datetime import datetime, timezone
from enum import Enum, IntEnum


class Status(str, Enum):
    """Lifecycle of a task."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class Priority(IntEnum):
    """Task priority. Lower value = more urgent (works directly with a min-heap)."""

    HIGH = 1
    MEDIUM = 2
    LOW = 3

    @classmethod
    def from_str(cls, value: "str | Priority") -> "Priority":
        if isinstance(value, Priority):
            return value
        try:
            return cls[str(value).strip().upper()]
        except KeyError as exc:
            valid = ", ".join(p.name.lower() for p in cls)
            raise ValueError(f"Unknown priority {value!r}; expected one of: {valid}") from exc


class Task:
    """A single unit of work.

    Each task owns its state and exposes explicit transitions (`start`,
    `complete`) rather than letting callers mutate `status` directly.
    """

    _seq = itertools.count(1)  # monotonic tie-breaker for stable heap ordering

    def __init__(self, title: str, priority: "str | Priority" = Priority.MEDIUM,
                 description: str = "") -> None:
        if not title or not title.strip():
            raise ValueError("Task title must be a non-empty string")
        self.id = str(uuid.uuid4())
        self.seq = next(Task._seq)
        self.title = title.strip()
        self.description = (description or "").strip()
        self.priority = Priority.from_str(priority)
        self.status = Status.TODO
        self.created_at = datetime.now(timezone.utc)

    def start(self) -> "Task":
        if self.status is Status.DONE:
            raise ValueError("Cannot start a task that is already done")
        self.status = Status.IN_PROGRESS
        return self

    def complete(self) -> "Task":
        self.status = Status.DONE
        return self

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.name.lower(),
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Task(id={self.id[:8]}, title={self.title!r}, priority={self.priority.name})"
