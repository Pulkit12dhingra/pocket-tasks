"""Task use-cases, independent of the Kivy presentation layer."""

from app.models.task import Task


class InvalidTaskError(ValueError):
    """Raised when a task does not contain usable text."""


class DuplicateTaskError(ValueError):
    """Raised when a task duplicates an existing task, ignoring case."""


class TaskService:
    """Coordinates task operations and persists successful changes."""

    def __init__(self, repository):
        self._repository = repository
        self._tasks = repository.load()

    @property
    def tasks(self) -> tuple[Task, ...]:
        """Return an immutable snapshot of the current tasks."""
        return tuple(self._tasks)

    def add(self, text: str) -> Task:
        """Add a task after trimming and case-insensitive duplicate checks."""
        if not isinstance(text, str) or not text.strip():
            raise InvalidTaskError("Enter a task before adding it.")
        clean_text = text.strip()
        candidate_key = clean_text.casefold()
        if any(task.text.strip().casefold() == candidate_key for task in self._tasks):
            raise DuplicateTaskError("A task with the same text already exists.")

        task = Task.create(clean_text)
        updated = [*self._tasks, task]
        self._repository.save(updated)
        self._tasks = updated
        return task

    def remove(self, task_id: str) -> bool:
        """Remove a task by its stable ID; return False if it does not exist."""
        updated = [task for task in self._tasks if task.id != task_id]
        if len(updated) == len(self._tasks):
            return False
        self._repository.save(updated)
        self._tasks = updated
        return True
