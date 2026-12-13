"""Behaviour contract for editing tasks: ADR 001 (docs/decisions/001-task-editing.md), rows C1–C11."""
from datetime import datetime

import pytest

from factories.task_factory import TaskFactory
from models.errors import TaskNotFoundError, ValidationError
from task_manager import TaskManager

DUE = datetime(2026, 12, 20, 18, 0)


@pytest.fixture
def manager():
    m = TaskManager()
    m.add_task(TaskFactory.create_task("simple", title="Milk", priority=2))  # ID 1
    m.add_task(TaskFactory.create_task("deadline", title="Report", priority=1, due_date=DUE))  # ID 2
    m.add_task(TaskFactory.create_task("recurring", title="Backup", interval_days=7, next_run=datetime(2026, 12, 1)))  # ID 3
    return m


def task(manager, task_id):
    return next(t for t in manager.get_all_tasks() if t.get_id() == task_id)


def snapshot(t):
    """Everything an edit could change, used to prove that a failed edit changed nothing."""
    return (t.get_title(), t._priority, t.get_due_date(), t.is_completed())


# --- Success cases -------------------------------------------------------

def test_c1_change_title(manager):
    manager.edit_task(1, title="Bread")
    assert task(manager, 1).get_title() == "Bread"


def test_c1_title_is_trimmed(manager):
    manager.edit_task(1, title="  Bread  ")
    assert task(manager, 1).get_title() == "Bread"


def test_c2_change_priority(manager):
    manager.edit_task(1, priority=3)
    assert task(manager, 1)._priority == 3


def test_c2_no_upper_limit_on_priority(manager):
    manager.edit_task(1, priority=10)
    assert task(manager, 1)._priority == 10


@pytest.mark.parametrize("new_due", [datetime(2027, 1, 15, 9, 0), datetime(2020, 1, 1, 9, 0)], ids=["future", "past"])
def test_c3_change_due_date(manager, new_due):
    manager.edit_task(2, due_date=new_due)
    assert task(manager, 2).get_due_date() == new_due


def test_c4_change_several_fields(manager):
    new_due = datetime(2027, 1, 1, 12, 0)
    manager.edit_task(2, title="Final report", priority=3, due_date=new_due)
    t = task(manager, 2)
    assert (t.get_title(), t._priority, t.get_due_date()) == ("Final report", 3, new_due)


def test_c5_no_fields_changes_nothing(manager):
    before = snapshot(task(manager, 2))
    manager.edit_task(2)
    assert snapshot(task(manager, 2)) == before


def test_edit_returns_the_edited_task(manager):
    assert manager.edit_task(1, title="Bread").get_id() == 1


def test_other_tasks_are_not_touched(manager):
    others = [snapshot(task(manager, i)) for i in (2, 3)]
    manager.edit_task(1, title="Bread", priority=5)
    assert [snapshot(task(manager, i)) for i in (2, 3)] == others


# --- Failure cases: every failure leaves the task unchanged --------------

def test_c6_unknown_id(manager):
    with pytest.raises(TaskNotFoundError, match="#99"):
        manager.edit_task(99, title="x")


@pytest.mark.parametrize("title", ["", "   "])
def test_c7_empty_title(manager, title):
    before = snapshot(task(manager, 1))
    with pytest.raises(ValidationError, match="Title cannot be empty"):
        manager.edit_task(1, title=title)
    assert snapshot(task(manager, 1)) == before


@pytest.mark.parametrize("priority", [0, -1, 2.5, "2", True])
def test_c8_invalid_priority(manager, priority):
    before = snapshot(task(manager, 1))
    with pytest.raises(ValidationError, match="Priority"):
        manager.edit_task(1, priority=priority)
    assert snapshot(task(manager, 1)) == before


@pytest.mark.parametrize("task_id", [1, 3], ids=["simple", "recurring"])
def test_c9_due_date_only_for_deadline_tasks(manager, task_id):
    before = snapshot(task(manager, task_id))
    with pytest.raises(ValidationError, match="Only deadline tasks"):
        manager.edit_task(task_id, due_date=datetime(2027, 1, 1))
    assert snapshot(task(manager, task_id)) == before


def test_due_date_must_be_a_datetime(manager):
    with pytest.raises(ValidationError):
        manager.edit_task(2, due_date="2027-01-01 10:00")
    assert task(manager, 2).get_due_date() == DUE


def test_c10_completed_task_cannot_be_edited(manager):
    manager.mark_task_completed(1)
    before = snapshot(task(manager, 1))
    with pytest.raises(ValidationError, match="Completed tasks"):
        manager.edit_task(1, title="Bread")
    assert snapshot(task(manager, 1)) == before


def test_c11_one_invalid_field_changes_nothing(manager):
    before = snapshot(task(manager, 2))
    with pytest.raises(ValidationError):
        manager.edit_task(2, title="Valid title", priority=0, due_date=datetime(2027, 1, 1))
    assert snapshot(task(manager, 2)) == before


# --- Persistence: edits survive save and load ----------------------------

def test_edited_task_survives_save_and_load(manager, tmp_path):
    path = str(tmp_path / "tasks.json")
    new_due = datetime(2027, 2, 1, 8, 30)
    manager.edit_task(2, title="Edited", priority=4, due_date=new_due)
    manager.save_to_file(path)

    manager.load_from_file(path)
    t = task(manager, 2)
    assert (t.get_title(), t._priority, t.get_due_date()) == ("Edited", 4, new_due)
