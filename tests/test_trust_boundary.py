"""Task files are user-editable input: invalid content gives a clear error, never a crash (#37)."""
import json

import pytest

from factories.task_factory import TaskFactory
from main import load_tasks_cli
from models.errors import DataFileError
from models.task import Task
from storage.file_storage import FileStorageManager
from task_manager import TaskManager

SIMPLE = {"id": 1, "title": "Milk", "is_completed": False, "priority": 1, "type": "SimpleTask"}
DEADLINE = {**SIMPLE, "type": "DeadlineTask", "due_date": "2026-12-20 18:00"}
RECURRING = {**SIMPLE, "type": "RecurringTask", "interval_days": 7, "next_run": "2026-12-01"}


def without(item, key):
    return {k: v for k, v in item.items() if k != key}


def write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


@pytest.mark.parametrize("content", [b"", b"{not json", b"\xff\xfe\x00", b"[" * 200_000],
                         ids=["empty", "broken", "not-utf8", "deeply-nested"])
def test_file_that_is_not_json(tmp_path, content):
    path = tmp_path / "tasks.json"
    path.write_bytes(content)
    with pytest.raises(DataFileError, match="not valid JSON"):
        FileStorageManager().load(str(path))


@pytest.mark.parametrize("data", [{}, None, "text", 5])
def test_content_must_be_a_list(tmp_path, data):
    with pytest.raises(DataFileError, match="list of tasks"):
        FileStorageManager().load(write_json(tmp_path / "t.json", data))


@pytest.mark.parametrize("item, problem", [
    ("text", "must be an object"),
    (without(SIMPLE, "type"), "unknown task type"),
    ({**SIMPLE, "type": "OtherTask"}, "unknown task type"),
    ({**SIMPLE, "type": []}, "unknown task type"),
    (without(SIMPLE, "title"), "title"),
    ({**SIMPLE, "title": 5}, "title"),
    (without(SIMPLE, "priority"), "priority"),
    ({**SIMPLE, "priority": "1"}, "priority"),
    ({**SIMPLE, "priority": True}, "priority"),
    ({**SIMPLE, "is_completed": "false"}, "is_completed"),
    (without(DEADLINE, "due_date"), "due_date"),
    ({**DEADLINE, "due_date": "2026-13-01 10:00"}, "due_date"),
    ({**RECURRING, "interval_days": "7"}, "interval_days"),
    ({**RECURRING, "next_run": None}, "next_run"),
])
def test_invalid_task_is_named_in_the_error(tmp_path, item, problem):
    path = write_json(tmp_path / "t.json", [SIMPLE, item])
    with pytest.raises(DataFileError, match=f"Task 2 in the file: .*{problem}"):
        FileStorageManager().load(path)


@pytest.mark.parametrize("item", [SIMPLE, DEADLINE, RECURRING], ids=lambda i: i["type"])
def test_valid_tasks_still_load(tmp_path, item):
    assert len(FileStorageManager().load(write_json(tmp_path / "t.json", [item]))) == 1


def test_files_the_app_itself_can_write_are_not_refused(tmp_path):
    """The menu accepts an empty title and priority 0, so such files exist and must still load."""
    item = {**SIMPLE, "title": "", "priority": 0}
    assert len(FileStorageManager().load(write_json(tmp_path / "t.json", [item]))) == 1


def test_failed_load_changes_nothing(tmp_path):
    manager = TaskManager()
    manager.add_task(TaskFactory.create_task("simple", title="Keep me"))
    next_id = Task._id_counter
    bad = write_json(tmp_path / "t.json", [{**SIMPLE, "id": 500}, {**SIMPLE, "priority": "x"}])

    with pytest.raises(DataFileError):
        manager.load_from_file(bad)

    assert [t.get_title() for t in manager.get_all_tasks()] == ["Keep me"]
    assert Task._id_counter == next_id


@pytest.mark.parametrize("name, message", [
    ("bad.json", "Cannot load"), ("missing.json", "Cannot open file"), ("", "Cannot open file")])
def test_cli_shows_a_message_instead_of_crashing(tmp_path, name, message):
    """Includes D2: an empty or missing file name crashed the CLI."""
    (tmp_path / "bad.json").write_text("{not json", encoding="utf-8")
    manager = TaskManager()
    manager.add_task(TaskFactory.create_task("simple", title="Keep me"))
    output = []
    load_tasks_cli(manager, read=lambda _: str(tmp_path / name) if name else "", write=output.append)
    assert len(output) == 1 and output[0].startswith(message)
    assert len(manager.get_all_tasks()) == 1
