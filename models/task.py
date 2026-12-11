from datetime import datetime
from models.itask import ITask

class Task(ITask):
    _id_counter = 1

    def __init__(self, title: str, description: str = "", priority: int = 1, task_id: int | None = None):
        if task_id is None:
            # New task: take the next free ID.
            self._id = Task._id_counter
            Task._id_counter += 1
        else:
            # Restored task (e.g. loaded from file): keep its ID and make sure
            # new tasks never get an ID that is already taken.
            self._id = task_id
            Task.reserve_ids_up_to(task_id)

        self._title = title
        self._description = description
        self._priority = priority
        self._completed = False

    @classmethod
    def reserve_ids_up_to(cls, max_id: int) -> None:
        """Make sure the next new task gets an ID greater than max_id."""
        cls._id_counter = max(cls._id_counter, max_id + 1)

    def get_id(self) -> int:
        return self._id

    def get_title(self) -> str:
        return self._title

    def get_description(self) -> str:
        return self._description

    def get_priority(self) -> int:
        return self._priority

    def set_title(self, title: str) -> None:
        """Change the title. Validation is done by TaskManager.edit_task."""
        self._title = title

    def set_priority(self, priority: int) -> None:
        """Change the priority. Validation is done by TaskManager.edit_task."""
        self._priority = priority

    def restore_completed(self, completed: bool) -> None:
        """Set the completion state read from storage.

        Unlike mark_completed(), this has no side effects: a recurring task is
        not rescheduled. Loading a file must not change the data (D11).
        """
        self._completed = completed

    def is_completed(self) -> bool:
        return self._completed

    def mark_completed(self) -> None:
        self._completed = True

    def get_info(self) -> str:
        status = "✓" if self._completed else "✗"
        return f"[{status}] (#{self._id}) {self._title} (Priority: {self._priority})"

    def get_due_date(self) -> datetime | None:
        # Базовая задача не имеет дедлайна
        return None
