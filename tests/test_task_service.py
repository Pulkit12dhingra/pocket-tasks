"""Unit tests for task-management behaviour."""

import pytest

from app.storage.json_repository import JsonTaskRepository
from app.services.task_service import (
    DuplicateTaskError,
    InvalidTaskError,
    TaskService,
)


class MemoryRepository:
    def __init__(self, tasks=None, fail_save=False):
        self.records = list(tasks or [])
        self.fail_save = fail_save

    def load(self):
        return list(self.records)

    def save(self, tasks):
        if self.fail_save:
            raise OSError("simulated storage failure")
        self.records = list(tasks)


@pytest.fixture
def service():
    return TaskService(MemoryRepository())


def test_add_trims_outer_whitespace_and_preserves_display_text(service):
    task = service.add("  Buy milk  ")
    assert task.text == "Buy milk"
    assert service.tasks == (task,)


@pytest.mark.parametrize("value", ["", " ", "\t\n", None, 42])
def test_add_rejects_empty_or_non_string_input(service, value):
    with pytest.raises(InvalidTaskError):
        service.add(value)
    assert service.tasks == ()


@pytest.mark.parametrize("value", ["buy milk", "BUY MILK", "  Buy Milk  "])
def test_duplicate_detection_is_case_insensitive_and_trimmed(service, value):
    service.add("Buy Milk")
    with pytest.raises(DuplicateTaskError):
        service.add(value)
    assert len(service.tasks) == 1


def test_duplicate_detection_uses_unicode_casefold(service):
    service.add("Straße")
    with pytest.raises(DuplicateTaskError):
        service.add("STRASSE")


def test_distinct_tasks_are_allowed(service):
    first = service.add("Buy milk")
    second = service.add("Buy bread")
    assert first.id != second.id
    assert [task.text for task in service.tasks] == ["Buy milk", "Buy bread"]


def test_task_ids_are_unique(service):
    ids = {service.add(f"Task {index}").id for index in range(20)}
    assert len(ids) == 20


def test_remove_deletes_by_id_not_by_text(service):
    first = service.add("Call home")
    second = service.add("Call work")
    assert service.remove(first.id) is True
    assert service.tasks == (second,)


def test_remove_unknown_id_is_a_noop(service):
    service.add("Call home")
    before = service.tasks
    assert service.remove("not-a-real-id") is False
    assert service.tasks == before


def test_failed_save_does_not_mutate_in_memory_state():
    repository = MemoryRepository(fail_save=True)
    service = TaskService(repository)
    with pytest.raises(OSError):
        service.add("Do not lose this")
    assert service.tasks == ()


def test_tasks_survive_service_recreation_and_deletion(tmp_path):
    path = tmp_path / "tasks.json"
    first_service = TaskService(JsonTaskRepository(path))
    task = first_service.add("Persistent task")

    restored_service = TaskService(JsonTaskRepository(path))
    assert restored_service.tasks == (task,)
    assert restored_service.remove(task.id) is True

    restarted_service = TaskService(JsonTaskRepository(path))
    assert restarted_service.tasks == ()
