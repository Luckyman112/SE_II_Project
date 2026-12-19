"""The sample file that was committed as tasks.json in Part I (retired, see docs/testing/retired-test-targets.md).

It is kept as data and must keep loading with the same values.
"""
from datetime import datetime
from pathlib import Path

from task_manager import TaskManager

SAMPLE = Path(__file__).parent / "data" / "tasks-part1-sample.json"


def test_part1_sample_still_loads():
    manager = TaskManager()
    manager.load_from_file(str(SAMPLE))
    tasks = {t.get_id(): t for t in manager.get_all_tasks()}
    assert {i: (type(t).__name__, t.get_title(), t.get_priority(), t.is_completed(), t.get_due_date())
            for i, t in tasks.items()} == {
        1: ("SimpleTask", "Купить хлеб", 2, True, None),
        2: ("DeadlineTask", "Сдать отчёт", 1, False, datetime(2025, 6, 14, 18, 0)),
    }
