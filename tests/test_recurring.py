from datetime import datetime

import pytest

from models.recurring_task import RecurringTask
from utils.date_calc import calculate_next_run_date


def test_next_run_date_adds_interval():
    assert calculate_next_run_date(datetime(2026, 12, 30), 3) == datetime(2027, 1, 2)


@pytest.mark.parametrize("interval", [0, -1])
def test_next_run_date_rejects_non_positive_interval(interval):
    with pytest.raises(ValueError):
        calculate_next_run_date(datetime(2026, 12, 1), interval)


def test_completing_recurring_task_reschedules_and_keeps_it_open():
    task = RecurringTask("Backup", 7, datetime(2026, 12, 1))
    task.mark_completed()
    assert task.get_due_date() == datetime(2026, 12, 8)
    assert task.is_completed() is False
