from datetime import datetime

import pytest

from factories.task_factory import TaskFactory
from models.deadline_task import DeadlineTask
from models.recurring_task import RecurringTask
from models.simple_task import SimpleTask


def test_creates_simple_task():
    task = TaskFactory.create_task("simple", title="Read", priority=2)
    assert isinstance(task, SimpleTask)
    assert task.get_title() == "Read"
    assert task.get_due_date() is None


def test_creates_deadline_task():
    due = datetime(2026, 12, 20, 18, 0)
    task = TaskFactory.create_task("deadline", title="Report", due_date=due)
    assert isinstance(task, DeadlineTask)
    assert task.get_due_date() == due


def test_creates_recurring_task():
    next_run = datetime(2026, 12, 20)
    task = TaskFactory.create_task("recurring", title="Backup", interval_days=7, next_run=next_run)
    assert isinstance(task, RecurringTask)
    assert task.get_due_date() == next_run


@pytest.mark.parametrize("task_type, extra", [
    ("simple", {}),
    ("deadline", {"due_date": datetime(2026, 12, 20)}),
    ("recurring", {"interval_days": 3, "next_run": datetime(2026, 12, 1)}),
])
def test_public_getters_for_every_task_type(task_type, extra):
    task = TaskFactory.create_task(task_type, title="x", description="notes", priority=4, **extra)
    assert task.get_priority() == 4
    assert task.get_description() == "notes"


def test_recurring_task_exposes_interval():
    task = TaskFactory.create_task("recurring", title="x", interval_days=3, next_run=datetime(2026, 12, 1))
    assert task.get_interval() == 3


def test_type_name_is_case_insensitive():
    assert isinstance(TaskFactory.create_task("SIMPLE", title="x"), SimpleTask)


def test_unknown_type_raises():
    with pytest.raises(ValueError):
        TaskFactory.create_task("weekly", title="x")


def test_new_tasks_get_increasing_ids():
    a = TaskFactory.create_task("simple", title="a")
    b = TaskFactory.create_task("simple", title="b")
    assert (a.get_id(), b.get_id()) == (1, 2)
