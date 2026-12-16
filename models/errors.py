class TaskNotFoundError(Exception):
    """No task has the requested ID."""


class DataFileError(Exception):
    """A task file has invalid content. The message is meant to be shown to the user."""


class ValidationError(Exception):
    """An edit was rejected. The message is meant to be shown to the user."""
