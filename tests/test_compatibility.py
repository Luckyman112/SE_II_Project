"""Files written by earlier versions must keep loading (#34). See tests/data/README.md."""
import json
from datetime import datetime
from pathlib import Path

import pytest

from task_manager import TaskManager

DATA = Path(__file__).parent / "data"


@pytest.fixture(params=["tasks-part1.json", "tasks-v0.1.0.json"])
def old_file(request):
    return DATA / request.param


def test_all_values_are_read(old_file):
    manager = TaskManager()
    manager.load_from_file(str(old_file))

    tasks = {t.get_id(): t for t in manager.get_all_tasks()}
    assert {i: (type(t).__name__, t.get_title(), t.get_priority(), t.is_completed(), t.get_due_date())
            for i, t in tasks.items()} == {
        1: ("SimpleTask", "Купить хлеб", 2, True, None),
        2: ("DeadlineTask", "Report", 1, False, datetime(2026, 12, 20, 18, 0)),
        3: ("RecurringTask", "Backup", 3, False, datetime(2026, 12, 8)),
    }
    assert tasks[3].get_interval() == 7


def test_saving_again_keeps_every_old_value(old_file, tmp_path):
    """New fields may be added later, but nothing from the old file may be lost or changed."""
    manager = TaskManager()
    manager.load_from_file(str(old_file))
    new_file = tmp_path / "tasks.json"
    manager.save_to_file(str(new_file))

    old = json.loads(old_file.read_text(encoding="utf-8"))
    new = {item["id"]: item for item in json.loads(new_file.read_text(encoding="utf-8"))}
    assert len(new) == len(old)
    for item in old:
        assert item.items() <= new[item["id"]].items()


def test_tasks_from_an_old_file_can_be_edited(old_file):
    manager = TaskManager()
    manager.load_from_file(str(old_file))
    assert manager.edit_task(2, title="Final report").get_title() == "Final report"
