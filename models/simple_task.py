from models.task import Task

class SimpleTask(Task):
    def __init__(self, title: str, description: str = "", priority: int = 1, task_id: int | None = None):
        super().__init__(title, description, priority, task_id)
