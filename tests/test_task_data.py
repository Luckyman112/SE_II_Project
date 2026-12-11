"""Tests for scripts/task_data.py (backup, check, restore of the task file)."""
import json
from datetime import datetime

import pytest

from factories.task_factory import TaskFactory
from scripts.task_data import DataFileError, backup, check, main, restore
from task_manager import TaskManager


@pytest.fixture
def data_file(tmp_path):
    m = TaskManager()
    m.add_task(TaskFactory.create_task("simple", title="Milk", priority=2))
    m.add_task(TaskFactory.create_task("deadline", title="Report", due_date=datetime(2026, 12, 20, 18, 0)))
    path = tmp_path / "tasks.json"
    m.save_to_file(str(path))
    return path


def test_check_counts_tasks(data_file):
    assert check(data_file) == 2


def test_check_rejects_missing_file(tmp_path):
    with pytest.raises(DataFileError, match="does not exist"):
        check(tmp_path / "nope.json")


@pytest.mark.parametrize("content", ["{not json", '[{"type": "DeadlineTask", "title": "x"}]'])
def test_check_rejects_damaged_file(tmp_path, content):
    path = tmp_path / "tasks.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(DataFileError, match="cannot be loaded"):
        check(path)


def test_backup_is_an_exact_copy(data_file, tmp_path):
    copy = backup(data_file, tmp_path / "backups")
    assert copy.parent == tmp_path / "backups"
    assert copy.read_bytes() == data_file.read_bytes()


def test_backup_refuses_damaged_source(tmp_path):
    bad = tmp_path / "tasks.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(DataFileError):
        backup(bad, tmp_path / "backups")
    assert not (tmp_path / "backups").exists()


def test_restore_replaces_file_and_keeps_the_old_one(data_file, tmp_path):
    good = backup(data_file, tmp_path / "backups")
    data_file.write_text("{damaged", encoding="utf-8")

    kept = restore(good, data_file)

    assert data_file.read_bytes() == good.read_bytes()
    assert kept.read_text(encoding="utf-8") == "{damaged"


def test_restore_when_data_file_is_lost(data_file, tmp_path):
    good = backup(data_file, tmp_path / "backups")
    data_file.unlink()
    assert restore(good, data_file) is None
    assert check(data_file) == 2


def test_restore_refuses_damaged_backup(data_file, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps([{"type": "SimpleTask"}]), encoding="utf-8")
    before = data_file.read_bytes()
    with pytest.raises(DataFileError):
        restore(bad, data_file)
    assert data_file.read_bytes() == before


def test_cli_returns_1_on_error(tmp_path, capsys):
    assert main(["check", str(tmp_path / "nope.json")]) == 1
    assert "does not exist" in capsys.readouterr().err


def test_cli_backup_and_restore(data_file, tmp_path, capsys):
    assert main(["backup", str(data_file), "--dir", str(tmp_path / "b")]) == 0
    copy = next((tmp_path / "b").iterdir())
    assert main(["restore", str(copy), str(data_file)]) == 0
    assert "Restored" in capsys.readouterr().out
