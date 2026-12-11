"""Acceptance tests for editing, derived from docs/requirements/feature_edit_task.md.

Each test name starts with the requirement (R1–R6) and the BDD scenario it checks.
R7 and R8 (CLI behaviour) are covered in tests/test_cli_edit.py.
The contract rows C1–C11 behind these requirements are tested in tests/test_edit_task.py.
"""
from datetime import datetime

import pytest

from factories.task_factory import TaskFactory
from models.errors import TaskNotFoundError, ValidationError
from task_manager import TaskManager


@pytest.fixture
def manager():
    m = TaskManager()
    m.add_task(TaskFactory.create_task("simple", title="Milk", priority=2))  # ID 1
    m.add_task(TaskFactory.create_task(
        "deadline", title="Report", priority=1, due_date=datetime(2026, 12, 20, 18, 0)))  # ID 2
    return m


def get(manager, task_id):
    return next(t for t in manager.get_all_tasks() if t.get_id() == task_id)


def state(t):
    return (t.get_title(), t.get_priority(), t.get_due_date(), t.is_completed())


def test_r1_scenario1_change_title(manager):
    manager.edit_task(1, title="Bread")
    assert get(manager, 1).get_title() == "Bread"


def test_r1_change_priority(manager):
    manager.edit_task(1, priority=4)
    assert get(manager, 1).get_priority() == 4


def test_r1_scenario3_change_deadline(manager):
    manager.edit_task(2, due_date=datetime(2027, 1, 15, 9, 0))
    assert get(manager, 2).get_due_date() == datetime(2027, 1, 15, 9, 0)


def test_r2_scenario2_no_changes_keeps_everything(manager):
    before = state(get(manager, 1))
    manager.edit_task(1)
    assert state(get(manager, 1)) == before


def test_r2_only_the_given_field_changes(manager):
    manager.edit_task(2, priority=3)
    t = get(manager, 2)
    assert (t.get_title(), t.get_priority(), t.get_due_date()) == ("Report", 3, datetime(2026, 12, 20, 18, 0))


@pytest.mark.parametrize("bad", [0, -1])
def test_r3_r4_scenario4_invalid_priority(manager, bad):
    with pytest.raises(ValidationError, match="Priority must be a whole number of 1 or more."):
        manager.edit_task(1, priority=bad)
    assert get(manager, 1).get_priority() == 2


def test_r3_scenario5_unknown_task(manager):
    with pytest.raises(TaskNotFoundError, match="Task #99 not found."):
        manager.edit_task(99, title="Anything")


def test_r4_rejected_edit_changes_nothing_even_partly(manager):
    before = state(get(manager, 2))
    # Title and priority are valid, the due date is not: nothing may change.
    with pytest.raises(ValidationError):
        manager.edit_task(2, title="New", priority=5, due_date="tomorrow")
    assert state(get(manager, 2)) == before


def test_r5_scenario6_completed_task_cannot_be_edited(manager):
    manager.mark_task_completed(1)
    with pytest.raises(ValidationError, match="Completed tasks cannot be edited."):
        manager.edit_task(1, title="Bread")
    assert get(manager, 1).get_title() == "Milk"


def test_r6_scenario7_edit_survives_save_and_load(manager, tmp_path):
    path = tmp_path / "tasks.json"
    manager.edit_task(2, title="Edited", priority=3, due_date=datetime(2027, 1, 15, 9, 0))
    manager.save_to_file(str(path))

    loaded = TaskManager()
    loaded.load_from_file(str(path))
    t = get(loaded, 2)
    assert (t.get_title(), t.get_priority(), t.get_due_date()) == ("Edited", 3, datetime(2027, 1, 15, 9, 0))
