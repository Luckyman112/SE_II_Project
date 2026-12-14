"""State invariants over every bounded sequence of operations (#33).

Runs every sequence of up to MAX_STEPS operations, so nothing depends on luck and a
failure names the exact sequence. After each step the manager is compared with
a small model (a dict of the expected values), and these invariants are checked:

I1  Task IDs are unique.
I2  A rejected operation changes nothing.
I3  A recurring task is never left completed.
I4  Save -> load gives the same tasks; save -> load -> save gives the same file.
"""
from datetime import datetime, timedelta
from itertools import product

import pytest

from factories.task_factory import TaskFactory
from models.errors import TaskNotFoundError, ValidationError
from models.task import Task
from task_manager import TaskManager

MAX_STEPS = 4
START = datetime(2026, 12, 1)


class World:
    """The real manager next to the expected state: {id: [title, priority, completed, date]}."""

    def __init__(self, path):
        Task._id_counter = 1
        self.path = path
        self.manager = TaskManager()
        self.expected = {}
        self.add("simple", "A")

    def add(self, kind, title):
        extra = {"interval_days": 7, "next_run": START} if kind == "recurring" else {}
        task = TaskFactory.create_task(kind, title=title, priority=2, **extra)
        assert task.get_id() not in self.expected, "a new task got an ID already in use"
        self.manager.add_task(task)
        self.expected[task.get_id()] = [title, 2, False, extra.get("next_run")]

    def actual(self):
        tasks = self.manager.get_all_tasks()
        ids = [t.get_id() for t in tasks]
        assert len(ids) == len(set(ids)), "I1: duplicate IDs"
        return {t.get_id(): [t.get_title(), t.get_priority(), t.is_completed(), t.get_due_date()] for t in tasks}


def add_simple(w):
    w.add("simple", "B")


def add_recurring(w):
    w.add("recurring", "R")


def complete_first(w):
    first = min(w.expected, default=1)
    task = w.expected.get(first)
    done = w.manager.mark_task_completed(first)
    assert done == (task is not None and not task[2])
    if done and task[3] is not None:
        task[3] += timedelta(days=7)  # I3: rescheduled, not completed
    elif done:
        task[2] = True


def remove_first(w):
    first = min(w.expected, default=1)
    assert w.manager.remove_task(first) == (first in w.expected)
    w.expected.pop(first, None)


def edit_last(w):
    last = max(w.expected, default=1)
    task = w.expected.get(last)
    if task is None or task[2]:
        with pytest.raises(TaskNotFoundError if task is None else ValidationError):
            w.manager.edit_task(last, title="Edited", priority=5)
    else:
        w.manager.edit_task(last, title="Edited", priority=5)
        task[0], task[1] = "Edited", 5


def rejected_edit(w):
    """I2: the title is valid and the priority is not, so neither may change."""
    with pytest.raises((TaskNotFoundError, ValidationError)):
        w.manager.edit_task(max(w.expected, default=1), title="Wrong", priority=0)


def save_and_load(w):
    """I4."""
    w.manager.save_to_file(str(w.path))
    first = w.path.read_bytes()
    w.manager = TaskManager()
    w.manager.load_from_file(str(w.path))
    w.manager.save_to_file(str(w.path))
    assert w.path.read_bytes() == first, "I4: saving a loaded file changed it"


OPERATIONS = [add_simple, add_recurring, complete_first, remove_first, edit_last, rejected_edit, save_and_load]


@pytest.mark.parametrize("first", OPERATIONS, ids=lambda op: op.__name__)
def test_invariants_hold_for_every_sequence(first, tmp_path):
    """Every step is checked, so the shorter sequences are covered as prefixes."""
    for rest in product(OPERATIONS, repeat=MAX_STEPS - 1):
        sequence = (first, *rest)
        w = World(tmp_path / "tasks.json")
        for step, operation in enumerate(sequence, start=1):
            done = " -> ".join(op.__name__ for op in sequence[:step])
            try:
                operation(w)
                actual = w.actual()
            except Exception as e:
                pytest.fail(f"After {done}: {type(e).__name__}: {e}")
            assert actual == w.expected, f"After {done}"
