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


def test_type_name_is_case_insensitive():
    assert isinstance(TaskFactory.create_task("SIMPLE", title="x"), SimpleTask)


def test_unknown_type_raises():
    with pytest.raises(ValueError):
        TaskFactory.create_task("weekly", title="x")


def test_new_tasks_get_increasing_ids():
    a = TaskFactory.create_task("simple", title="a")
    b = TaskFactory.create_task("simple", title="b")
    assert (a.get_id(), b.get_id()) == (1, 2)
