import json
from datetime import datetime

import pytest

from factories.task_factory import TaskFactory
from storage.file_storage import FileStorageManager
from task_manager import TaskManager


@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "tasks.json")


def save_and_load(tasks, path):
    storage = FileStorageManager()
    storage.save(path, tasks)
    return storage.load(path)


def test_round_trip_keeps_type_title_priority_and_status(path):
    simple = TaskFactory.create_task("simple", title="Read", priority=2)
    simple.mark_completed()
    deadline = TaskFactory.create_task("deadline", title="Report", priority=1, due_date=datetime(2026, 12, 20, 18, 0))
    recurring = TaskFactory.create_task("recurring", title="Backup", interval_days=7, next_run=datetime(2026, 12, 1))

    loaded = save_and_load([simple, deadline, recurring], path)

    assert [type(t).__name__ for t in loaded] == ["SimpleTask", "DeadlineTask", "RecurringTask"]
    assert [t.get_title() for t in loaded] == ["Read", "Report", "Backup"]
    assert [t.get_priority() for t in loaded] == [2, 1, 1]
    assert [t.is_completed() for t in loaded] == [True, False, False]
    assert loaded[1].get_due_date() == datetime(2026, 12, 20, 18, 0)
    assert loaded[2].get_due_date() == datetime(2026, 12, 1)


def test_ids_stay_the_same_after_save_and_load(path):
    """D5, fixed in PR #11."""
    manager = TaskManager()
    for title in ["a", "b", "c"]:
        manager.add_task(TaskFactory.create_task("simple", title=title))
    manager.remove_task(2)
    manager.save_to_file(path)

    manager.load_from_file(path)
    assert sorted(t.get_id() for t in manager.get_all_tasks()) == [1, 3]

    manager.load_from_file(path)
    assert sorted(t.get_id() for t in manager.get_all_tasks()) == [1, 3]


def test_new_task_after_load_gets_unused_id(path):
    manager = TaskManager()
    for title in ["a", "b"]:
        manager.add_task(TaskFactory.create_task("simple", title=title))
    manager.save_to_file(path)

    manager.load_from_file(path)
    manager.add_task(TaskFactory.create_task("simple", title="c"))
    assert sorted(t.get_id() for t in manager.get_all_tasks()) == [1, 2, 3]


def test_old_file_with_missing_and_duplicate_ids_still_loads(path):
    item = {"title": "x", "is_completed": False, "priority": 1, "type": "SimpleTask"}
    with open(path, "w", encoding="utf-8") as f:
        json.dump([item, {**item, "id": 1}, {**item, "id": 1}, {**item, "id": 2}], f)

    ids = [t.get_id() for t in FileStorageManager().load(path)]
    assert len(ids) == 4
    assert len(set(ids)) == 4


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        FileStorageManager().load(str(tmp_path / "missing.json"))


@pytest.mark.xfail(strict=True, reason="D4: description is not saved")
def test_description_survives_save_and_load(path):
    task = TaskFactory.create_task("simple", title="Read", description="chapter 3")
    loaded = save_and_load([task], path)
    assert loaded[0].get_description() == "chapter 3"


def test_loading_does_not_change_completed_recurring_task(path):
    """D11: loading must not reschedule a recurring task."""
    task = TaskFactory.create_task("recurring", title="Backup", interval_days=7, next_run=datetime(2026, 12, 1))
    task._completed = True
    loaded = save_and_load([task], path)
    assert loaded[0].get_due_date() == datetime(2026, 12, 1)
    assert loaded[0].is_completed() is True


def test_save_load_save_gives_identical_file(path, tmp_path):
    """Loading and saving again must not change any data."""
    simple = TaskFactory.create_task("simple", title="Read", priority=2)
    simple.mark_completed()
    recurring = TaskFactory.create_task("recurring", title="Backup", interval_days=7, next_run=datetime(2026, 12, 1))
    recurring._completed = True
    deadline = TaskFactory.create_task("deadline", title="Report", due_date=datetime(2026, 12, 20, 18, 0))
    FileStorageManager().save(path, [simple, recurring, deadline])

    second = str(tmp_path / "second.json")
    FileStorageManager().save(second, FileStorageManager().load(path))

    with open(path, encoding="utf-8") as a, open(second, encoding="utf-8") as b:
        assert json.load(a) == json.load(b)
