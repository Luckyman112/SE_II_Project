"""Tasks are listed before the CLI asks for an ID: ADR 002, contract rows E1–E4."""
import pytest

import main
from factories.task_factory import TaskFactory
from strategies.sort_by_priority import SortByPriority
from task_manager import TaskManager

OPEN = "[✗] (#1) Milk (Priority: 2)"
DONE = "[✓] (#2) Bread (Priority: 1)"


@pytest.fixture
def manager(monkeypatch):
    """A manager with one open and one completed task, used by main.main()."""
    m = TaskManager()
    m.add_task(TaskFactory.create_task("simple", title="Milk", priority=2))
    m.add_task(TaskFactory.create_task("simple", title="Bread", priority=1))
    m.mark_task_completed(2)
    monkeypatch.setattr(main, "TaskManager", lambda: m)
    return m


def run_menu(monkeypatch, capsys, *answers):
    """Run the real menu loop. Returns the output printed before each prompt: [(prompt, text), ...]."""
    replies = iter([*answers, "0"])
    log = []

    def fake_input(prompt=""):
        log.append((prompt, capsys.readouterr().out))
        return next(replies)

    monkeypatch.setattr("builtins.input", fake_input)
    # edit_task_cli took "input" as a default argument at import time, so pass the fake one in.
    edit = main.edit_task_cli
    monkeypatch.setattr(main, "edit_task_cli", lambda manager: edit(manager, read=fake_input))
    with pytest.raises(SystemExit):
        main.main()
    return log


def test_e1_delete_lists_all_tasks_before_asking(manager, monkeypatch, capsys):
    prompt, shown = run_menu(monkeypatch, capsys, "6", "1")[1]
    assert "ID" in prompt
    assert OPEN in shown and DONE in shown


@pytest.mark.parametrize("answers", [("5", "1"), ("10", "1", "", "")], ids=["complete", "edit"])
def test_e2_complete_and_edit_list_only_open_tasks(manager, monkeypatch, capsys, answers):
    prompt, shown = run_menu(monkeypatch, capsys, *answers)[1]
    assert "ID" in prompt
    assert OPEN in shown and DONE not in shown


@pytest.mark.parametrize("item, message", [("5", "Нет открытых задач."), ("10", "Нет открытых задач."), ("6", "Нет задач.")])
def test_e3_nothing_to_choose_from(manager, monkeypatch, capsys, item, message):
    manager.remove_task(1)
    if item == "6":
        manager.remove_task(2)
    log = run_menu(monkeypatch, capsys, item)
    assert message in log[1][1]
    assert not any("ID" in prompt for prompt, _ in log)


def test_e4_list_uses_the_current_sort_order_and_changes_nothing(manager):
    manager.set_sort_strategy(SortByPriority())
    before = [t.get_info() for t in manager.get_all_tasks()]
    lines = []
    assert main.show_tasks_to_choose(manager, only_open=False, write=lines.append)
    assert lines == before == [DONE, OPEN]
    assert [t.get_info() for t in manager.get_all_tasks()] == before
