"""Atomic JSON persistence for task records."""

import json
import os
import tempfile
from pathlib import Path

from app.models.task import Task


SCHEMA_VERSION = 1


class StorageError(RuntimeError):
    """Raised when task data cannot safely be read or written."""


class JsonTaskRepository:
    """Store tasks in a versioned JSON document using atomic replacement."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def load(self) -> list[Task]:
        """Load tasks; a missing file represents a new, empty installation."""
        if not self.path.exists():
            return []
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise StorageError(f"Could not read task data at {self.path}.") from exc

        if not isinstance(payload, dict) or payload.get("schema_version") != SCHEMA_VERSION:
            raise StorageError("Task data has an unsupported or invalid schema version.")
        records = payload.get("tasks")
        if not isinstance(records, list):
            raise StorageError("Task data must contain a tasks list.")

        try:
            tasks = [Task.from_dict(record) for record in records]
        except (TypeError, ValueError) as exc:
            raise StorageError("Task data contains an invalid task record.") from exc

        ids = [task.id for task in tasks]
        names = [task.text.strip().casefold() for task in tasks]
        if len(ids) != len(set(ids)) or len(names) != len(set(names)):
            raise StorageError("Task data contains duplicate IDs or task names.")
        return tasks

    def save(self, tasks: list[Task]) -> None:
        """Write a complete snapshot and atomically replace the previous file."""
        payload = {
            "schema_version": SCHEMA_VERSION,
            "tasks": [
                {"id": task.id, "text": task.text, "created_at": task.created_at}
                for task in tasks
            ],
        }
        temporary_path = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            file_descriptor, temporary_name = tempfile.mkstemp(
                prefix=f".{self.path.name}.", suffix=".tmp", dir=self.path.parent
            )
            temporary_path = Path(temporary_name)
            with os.fdopen(file_descriptor, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_path, self.path)
        except (OSError, TypeError, ValueError) as exc:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass
            raise StorageError(f"Could not save task data at {self.path}.") from exc
