"""Streamlit edit form (requirements R1, R3, R4, R5, R7), run with Streamlit's own AppTest.

Closes the gap found in docs/testing/h3-test-report.md: planted bugs M14 and M15 survived
because no test ran app.py. The flow is in docs/ui/edit-task-flow.md.
"""
from datetime import date, datetime, time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from factories.task_factory import TaskFactory
from task_manager import TaskManager

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture
def app():
    manager = TaskManager()
    manager.add_task(TaskFactory.create_task("simple", title="Milk", priority=2))  # ID 1
    manager.add_task(TaskFactory.create_task(
        "deadline", title="Report", priority=1, due_date=datetime(2026, 12, 20, 18, 0)))  # ID 2
    at = AppTest.from_file(APP, default_timeout=30)
    at.session_state["manager"] = manager
    at.run()
    assert not at.exception
    return at


def get(app, task_id):
    return next(t for t in app.session_state["manager"].get_all_tasks() if t.get_id() == task_id)


def open_form(app, task_id):
    app.button(key=f"edit_{task_id}").click().run()


def field(app, kind, label):
    """A field of the edit form. The sidebar has its own "Priority", so only the main area is searched."""
    return next(w for w in app.main.get(kind) if w.label == label)


def press(app, label):
    next(b for b in app.main.button if b.label == label).click().run()
    assert not app.exception


def is_open(app):
    return any(b.label == "Save" for b in app.main.button)


def test_form_shows_the_current_values(app):
    open_form(app, 2)
    assert field(app, "text_input", "Title").value == "Report"
    assert field(app, "select_slider", "Priority").value == "High"
    assert field(app, "date_input", "Due Date").value == date(2026, 12, 20)
    assert field(app, "time_input", "Due Time").value == time(18, 0)


def test_simple_task_has_no_due_date_fields(app):
    open_form(app, 1)
    assert not app.main.date_input and not app.main.time_input


def test_change_title_and_priority(app):
    open_form(app, 1)
    field(app, "text_input", "Title").set_value("Bread")
    field(app, "select_slider", "Priority").set_value("High")
    press(app, "Save")
    assert (get(app, 1).get_title(), get(app, 1).get_priority()) == ("Bread", 1)
    assert [m.value for m in app.success] == ["Task updated."]
    assert not is_open(app)


def test_change_due_date(app):
    open_form(app, 2)
    field(app, "date_input", "Due Date").set_value(date(2027, 1, 15))
    field(app, "time_input", "Due Time").set_value(time(9, 0))
    press(app, "Save")
    assert get(app, 2).get_due_date() == datetime(2027, 1, 15, 9, 0)


def test_empty_title_shows_the_error_and_changes_nothing(app):
    """Scenario 8: the message comes from TaskManager.edit_task and the form stays open."""
    open_form(app, 1)
    field(app, "text_input", "Title").set_value("   ")
    field(app, "select_slider", "Priority").set_value("High")
    press(app, "Save")
    assert [e.value for e in app.error] == ["Title cannot be empty."]
    assert is_open(app)
    assert (get(app, 1).get_title(), get(app, 1).get_priority()) == ("Milk", 2)


def test_cancel_changes_nothing(app):
    open_form(app, 1)
    field(app, "text_input", "Title").set_value("Bread")
    press(app, "Cancel")
    assert get(app, 1).get_title() == "Milk"
    assert not is_open(app)


def test_priority_above_3_is_kept_unless_changed(app):
    """The CLI allows any priority from 1. The form shows it as Low and must not overwrite it."""
    get(app, 1).set_priority(7)
    app.run()
    open_form(app, 1)
    field(app, "text_input", "Title").set_value("Bread")
    press(app, "Save")
    assert (get(app, 1).get_title(), get(app, 1).get_priority()) == ("Bread", 7)


def test_completed_task_has_no_edit_button(app):
    """Scenario 6."""
    app.button(key="btn_1").click().run()
    keys = [b.key for b in app.main.button]
    assert get(app, 1).is_completed()
    assert "edit_1" not in keys
    assert "edit_2" in keys
