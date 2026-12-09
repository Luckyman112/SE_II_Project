import pytest

from models.task import Task


@pytest.fixture(autouse=True)
def reset_task_ids():
    """Task IDs come from a class-level counter. Reset it so tests do not depend on each other."""
    Task._id_counter = 1
    yield
    Task._id_counter = 1
