from datetime import datetime

from factories.task_factory import TaskFactory
from strategies.sort_by_date import SortByDate
from strategies.sort_by_name import SortByName
from strategies.sort_by_priority import SortByPriority


def titles(tasks):
    return [t.get_title() for t in tasks]


def test_sort_by_name():
    tasks = [TaskFactory.create_task("simple", title=t) for t in ["c", "a", "b"]]
    assert titles(SortByName().sort(tasks)) == ["a", "b", "c"]


def test_sort_by_priority_highest_first():
    tasks = [
        TaskFactory.create_task("simple", title="low", priority=3),
        TaskFactory.create_task("simple", title="high", priority=1),
        TaskFactory.create_task("simple", title="mid", priority=2),
    ]
    assert titles(SortByPriority().sort(tasks)) == ["high", "mid", "low"]


def test_sort_by_date_puts_tasks_without_date_last():
    tasks = [
        TaskFactory.create_task("simple", title="none"),
        TaskFactory.create_task("deadline", title="late", due_date=datetime(2026, 12, 31)),
        TaskFactory.create_task("deadline", title="early", due_date=datetime(2026, 12, 1)),
    ]
    assert titles(SortByDate().sort(tasks)) == ["early", "late", "none"]


def test_sorting_does_not_change_input_list():
    tasks = [TaskFactory.create_task("simple", title=t) for t in ["b", "a"]]
    SortByName().sort(tasks)
    assert titles(tasks) == ["b", "a"]
