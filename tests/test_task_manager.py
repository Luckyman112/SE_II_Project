from datetime import datetime, timedelta

from factories.task_factory import TaskFactory
from models.notification import INotificationSubscriber
from task_manager import TaskManager


def make_manager(*titles):
    manager = TaskManager()
    for title in titles:
        manager.add_task(TaskFactory.create_task("simple", title=title))
    return manager


def test_add_and_list_tasks():
    manager = make_manager("a", "b")
    assert len(manager.get_all_tasks()) == 2


def test_remove_existing_task():
    manager = make_manager("a", "b")
    assert manager.remove_task(1) is True
    assert [t.get_id() for t in manager.get_all_tasks()] == [2]


def test_remove_unknown_task_returns_false():
    manager = make_manager("a")
    assert manager.remove_task(99) is False
    assert len(manager.get_all_tasks()) == 1


def test_mark_completed():
    manager = make_manager("a")
    assert manager.mark_task_completed(1) is True
    assert manager.get_all_tasks()[0].is_completed() is True


def test_mark_completed_twice_returns_false():
    manager = make_manager("a")
    manager.mark_task_completed(1)
    assert manager.mark_task_completed(1) is False


class RecordingSubscriber(INotificationSubscriber):
    def __init__(self):
        self.messages = []

    def update(self, task, message):
        self.messages.append(task.get_title())


def test_notifies_only_open_tasks_due_within_one_hour():
    manager = TaskManager()
    now = datetime.now()
    manager.add_task(TaskFactory.create_task("deadline", title="soon", due_date=now + timedelta(minutes=30)))
    manager.add_task(TaskFactory.create_task("deadline", title="later", due_date=now + timedelta(days=2)))
    done = TaskFactory.create_task("deadline", title="done", due_date=now + timedelta(minutes=10))
    done.mark_completed()
    manager.add_task(done)

    recorder = RecordingSubscriber()
    manager._publisher.subscribe(recorder)
    manager.check_notifications()

    assert recorder.messages == ["soon"]
