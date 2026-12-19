"""CLI tests for menu item 10 "Edit task" (main.edit_task_cli).

Requirements R7 (same rules as the domain) and R8 (wrong input never crashes the CLI)
from docs/requirements/feature_edit_task.md. The flow is in docs/ui/edit-task-flow.md.
"""
from datetime import datetime

import pytest

from factories.task_factory import TaskFactory
from main import edit_task_cli
from task_manager import TaskManager

DUE = datetime(2026, 12, 20, 18, 0)


@pytest.fixture
def manager():
    m = TaskManager()
    m.add_task(TaskFactory.create_task("simple", title="Milk", priority=2))  # ID 1
    m.add_task(TaskFactory.create_task("deadline", title="Report", priority=1, due_date=DUE))  # ID 2
    return m


def run(manager, *answers):
    """Run the edit flow with scripted answers. Returns (printed lines, prompts shown)."""
    replies = iter(answers)
    prompts, output = [], []

    def read(prompt):
        prompts.append(prompt)
        return next(replies)

    edit_task_cli(manager, read=read, write=output.append)
    return output, prompts


def get(manager, task_id):
    return next(t for t in manager.get_all_tasks() if t.get_id() == task_id)


def test_scenario1_change_title(manager):
    output, _ = run(manager, "1", "Bread", "")
    assert get(manager, 1).get_title() == "Bread"
    assert output == ["Task #1 updated."]


def test_prompts_show_current_values(manager):
    _, prompts = run(manager, "2", "", "", "")
    assert prompts == [
        "Task ID: ",
        "Title [Report]: ",
        "Priority (1 = highest) [1]: ",
        "Due date (YYYY-MM-DD HH:MM) [2026-12-20 18:00]: ",
    ]


def test_simple_task_is_not_asked_for_a_due_date(manager):
    _, prompts = run(manager, "1", "", "")
    assert len(prompts) == 3


def test_scenario2_enter_everywhere_changes_nothing(manager):
    output, _ = run(manager, "1", "", "")
    t = get(manager, 1)
    assert (t.get_title(), t.get_priority()) == ("Milk", 2)
    assert output == []


def test_scenario3_change_deadline(manager):
    output, _ = run(manager, "2", "", "", "2027-01-15 09:00")
    assert get(manager, 2).get_due_date() == datetime(2027, 1, 15, 9, 0)
    assert output == ["Task #2 updated."]


@pytest.mark.parametrize("bad", ["0", "abc", "-3", "1.5"])
def test_scenario4_invalid_priority(manager, bad):
    output, _ = run(manager, "1", "", bad)
    assert output == ["Priority must be a whole number of 1 or more."]
    assert get(manager, 1).get_priority() == 2


def test_invalid_priority_keeps_a_valid_new_title_unapplied(manager):
    run(manager, "1", "Bread", "0")
    assert get(manager, 1).get_title() == "Milk"


@pytest.mark.parametrize("bad", ["2027-13-01 09:00", "tomorrow", "2027-01-15"])
def test_invalid_due_date(manager, bad):
    output, _ = run(manager, "2", "", "", bad)
    assert output == ["Use the format YYYY-MM-DD HH:MM."]
    assert get(manager, 2).get_due_date() == DUE


@pytest.mark.parametrize("raw_id, shown", [("99", "99"), ("abc", "abc"), ("", "")])
def test_scenario5_unknown_or_wrong_id(manager, raw_id, shown):
    output, prompts = run(manager, raw_id)
    assert output == [f"Task #{shown} not found."]
    assert prompts == ["Task ID: "]


def test_scenario6_completed_task(manager):
    manager.mark_task_completed(1)
    output, prompts = run(manager, "1")
    assert output == ["Completed tasks cannot be edited."]
    assert prompts == ["Task ID: "]


def test_scenario8_empty_title_means_no_change(manager):
    run(manager, "1", "   ", "5")
    t = get(manager, 1)
    assert (t.get_title(), t.get_priority()) == ("Milk", 5)


def test_title_is_trimmed_like_in_the_domain(manager):
    run(manager, "1", "  Bread  ", "")
    assert get(manager, 1).get_title() == "Bread"
