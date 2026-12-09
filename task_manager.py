from datetime import datetime
from typing import List
from models.itask import ITask
from models.deadline_task import DeadlineTask
from models.errors import TaskNotFoundError, ValidationError
from factories.task_factory import TaskFactory
from models.notification import NotificationPublisher
from models.console_subscriber import ConsoleSubscriber
from strategies.sort_strategy import ISortStrategy 
from strategies.sort_by_name import SortByName

class TaskManager:
    def __init__(self):
        self._tasks: List[ITask] = []
        self._next_id = 1

        self._publisher = NotificationPublisher()
        self._console_sub = ConsoleSubscriber()
        self._publisher.subscribe(self._console_sub)

        self._sort_strategy: ISortStrategy = SortByName()

    def set_sort_strategy(self, strategy: ISortStrategy) -> None:
        self._sort_strategy = strategy

    def add_task(self, task: ITask) -> None:
        self._tasks.append(task)

    def remove_task(self, task_id: int) -> bool:
        for t in self._tasks:
            if t.get_id() == task_id:
                self._tasks.remove(t)
                return True
        return False

    def mark_task_completed(self, task_id: int) -> bool:
        for t in self._tasks:
            if t.get_id() == task_id and not t.is_completed():
                t.mark_completed()
                return True
        return False

    def edit_task(
        self,
        task_id: int,
        title: str | None = None,
        priority: int | None = None,
        due_date: datetime | None = None,
    ) -> ITask:
        """Edit an open task. See docs/decisions/001-task-editing.md.

        Only the arguments that are passed change. All of them are validated
        before anything is changed, so on any error the task stays as it was.

        Raises:
            TaskNotFoundError: no task has this ID.
            ValidationError: the task is completed or a value is invalid.
        """
        task = self._find_task(task_id)
        if task is None:
            raise TaskNotFoundError(f"Task #{task_id} not found.")
        if task.is_completed():
            raise ValidationError("Completed tasks cannot be edited.")

        if title is not None:
            if not isinstance(title, str) or not title.strip():
                raise ValidationError("Title cannot be empty.")
            title = title.strip()
        if priority is not None:
            # bool is a subclass of int, but True/False is not a priority.
            if not isinstance(priority, int) or isinstance(priority, bool) or priority < 1:
                raise ValidationError("Priority must be a whole number of 1 or more.")
        if due_date is not None:
            if not isinstance(task, DeadlineTask):
                raise ValidationError("Only deadline tasks have a due date.")
            if not isinstance(due_date, datetime):
                raise ValidationError("Use the format YYYY-MM-DD HH:MM.")

        if title is not None:
            task.set_title(title)
        if priority is not None:
            task.set_priority(priority)
        if due_date is not None:
            task.set_due_date(due_date)
        return task

    def _find_task(self, task_id: int) -> ITask | None:
        for t in self._tasks:
            if t.get_id() == task_id:
                return t
        return None

    def get_all_tasks(self) -> List[ITask]:
        return self._sort_strategy.sort(self._tasks)

    def list_tasks(self) -> None:
        sorted_list = self.get_all_tasks()
        print("\n---- All Tasks ----")
        for t in sorted_list:
            print(t.get_info())
        print("-------------------\n")

    def check_notifications(self) -> None:
        self._publisher.check_tasks(self._tasks)

    def save_to_file(self, filename: str) -> None:
        from storage.file_storage import FileStorageManager
        fsm = FileStorageManager()
        fsm.save(filename, self._tasks)

    def load_from_file(self, filename: str) -> None:
        from storage.file_storage import FileStorageManager
        fsm = FileStorageManager()
        self._tasks = fsm.load(filename)