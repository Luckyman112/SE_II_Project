class TaskNotFoundError(Exception):
    """No task has the requested ID."""


class ValidationError(Exception):
    """An edit was rejected. The message is meant to be shown to the user."""
