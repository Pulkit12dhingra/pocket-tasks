"""Persistence and data-integrity tests for the JSON repository."""

import json

import pytest

from app.models.task import Task
from app.storage.json_repository import JsonTaskRepository, StorageError


def make_task(text="Plan the week", task_id="task-1"):
    return Task(id=task_id, text=text, created_at="2026-11-28T10:30:00Z")


def test_missing_file_loads_as_empty(tmp_path):
    repository = JsonTaskRepository(tmp_path / "tasks.json")
    assert repository.load() == []
    assert not repository.path.exists()


def test_save_and_load_round_trip(tmp_path):
    repository = JsonTaskRepository(tmp_path / "nested" / "tasks.json")
    tasks = [make_task(), make_task("Café", "task-2")]
    repository.save(tasks)
    assert repository.load() == tasks


def test_saved_file_has_versioned_document_shape(tmp_path):
    path = tmp_path / "tasks.json"
    JsonTaskRepository(path).save([make_task()])
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == 1
    assert len(payload["tasks"]) == 1


def test_malformed_json_raises_without_overwriting_source(tmp_path):
    path = tmp_path / "tasks.json"
    original = b'{"schema_version":'
    path.write_bytes(original)
    repository = JsonTaskRepository(path)
    with pytest.raises(StorageError):
        repository.load()
    assert path.read_bytes() == original


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"schema_version": 99, "tasks": []},
        {"schema_version": 1, "tasks": {}},
        {"schema_version": 1, "tasks": [{"id": "x"}]},
    ],
)
def test_invalid_schema_or_records_raise_storage_error(tmp_path, payload):
    path = tmp_path / "tasks.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(StorageError):
        JsonTaskRepository(path).load()


def test_duplicate_ids_in_file_are_rejected(tmp_path):
    path = tmp_path / "tasks.json"
    task = make_task()
    JsonTaskRepository(path).save([task, task])
    with pytest.raises(StorageError):
        JsonTaskRepository(path).load()


def test_duplicate_names_ignoring_case_in_file_are_rejected(tmp_path):
    path = tmp_path / "tasks.json"
    JsonTaskRepository(path).save([make_task("Write report"), make_task("WRITE REPORT", "task-2")])
    with pytest.raises(StorageError):
        JsonTaskRepository(path).load()


def test_atomic_save_leaves_no_temporary_files(tmp_path):
    path = tmp_path / "tasks.json"
    JsonTaskRepository(path).save([make_task()])
    assert list(tmp_path.glob(".tasks.json.*.tmp")) == []
    assert JsonTaskRepository(path).load() == [make_task()]


def test_task_text_with_unicode_and_special_characters_is_preserved(tmp_path):
    repository = JsonTaskRepository(tmp_path / "tasks.json")
    task = make_task('Review "quotes", café, 東京 and 🙂')
    repository.save([task])
    assert repository.load() == [task]
