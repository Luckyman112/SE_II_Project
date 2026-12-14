"""End to end: the real program in its own process with a real task file, no mocks (#35)."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_cli(folder, *lines):
    """Start main.py in folder, type the lines, return what it printed."""
    result = subprocess.run(
        [sys.executable, str(ROOT / "main.py")],
        input="\n".join(lines) + "\n", cwd=folder, capture_output=True, encoding="utf-8", timeout=30,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},  # without it the Russian menu crashes on cp1252 (D3)
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_tasks_survive_between_two_runs_of_the_program(tmp_path):
    run_cli(
        tmp_path,
        "1", "Купить хлеб", "", "2",
        "2", "Report", "", "1", "2099-12-20 18:00",
        "10", "2", "Final report", "", "2099-12-21 09:00",
        "5", "1",
        "8", "tasks.json",
        "0",
    )
    saved = json.loads((tmp_path / "tasks.json").read_text(encoding="utf-8"))
    assert saved == [
        {"id": 1, "title": "Купить хлеб", "is_completed": True, "priority": 2, "type": "SimpleTask"},
        {"id": 2, "title": "Final report", "is_completed": False, "priority": 1, "type": "DeadlineTask",
         "due_date": "2099-12-21 09:00"},
    ]

    output = run_cli(tmp_path, "9", "tasks.json", "4", "0")
    assert "[✓] (#1) Купить хлеб (Priority: 2)" in output
    assert "[✗] (#2) Final report (Priority: 1)  [Due: 2099-12-21 09:00]" in output


def test_new_task_in_a_second_run_gets_a_free_id(tmp_path):
    run_cli(tmp_path, "1", "First", "", "1", "8", "tasks.json", "0")
    run_cli(tmp_path, "9", "tasks.json", "1", "Second", "", "1", "8", "tasks.json", "0")
    saved = json.loads((tmp_path / "tasks.json").read_text(encoding="utf-8"))
    assert [(t["id"], t["title"]) for t in saved] == [(1, "First"), (2, "Second")]
