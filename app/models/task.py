"""Task domain model."""

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class Task:
    """A single task with a stable identifier and creation timestamp."""

    id: str
    text: str
    created_at: str

    @classmethod
    def create(cls, text: str) -> "Task":
        """Create a task with a UUID and an ISO-8601 UTC timestamp."""
        return cls(
            id=uuid4().hex,
            text=text,
            created_at=(
                datetime.now(timezone.utc)
                .isoformat(timespec="seconds")
                .replace("+00:00", "Z")
            ),
        )

    @classmethod
    def from_dict(cls, value: dict) -> "Task":
        """Build a task from persisted data, rejecting incomplete records."""
        if not isinstance(value, dict):
            raise ValueError("Each task must be a JSON object.")
        task_id = value.get("id")
        text = value.get("text")
        created_at = value.get("created_at")
        if not all(isinstance(item, str) and item.strip() for item in (task_id, text, created_at)):
            raise ValueError("Task records require non-empty id, text and created_at strings.")
        return cls(id=task_id, text=text, created_at=created_at)
