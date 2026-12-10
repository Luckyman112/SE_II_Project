# Task Management System (Python)

A lightweight, pattern-driven task manager with a terminal (CLI) interface and a Streamlit web dashboard. It tracks simple, deadline and recurring tasks.

This repository is the **Software Engineering II team project**. It continues the Part I project [`task-manager-cli`](https://github.com/Luckyman112/task-manager-cli) with its full history preserved. The Part I end state is tagged `baseline-part1`.

Team, roles, baseline and known defects: see [`docs/ONBOARDING.md`](docs/ONBOARDING.md).

## Features

- **Three task types** (Factory Method): simple, deadline (due date and time) and recurring (interval in days).
- **Sorting** (Strategy): by name, priority or due date.
- **Deadline notifications** (Observer): a message when a deadline is within one hour or already passed.
- **Recurring tasks**: completing one moves its next run date forward by the interval.
- **Persistence**: save and load tasks as JSON (CLI).
- **Web dashboard** (Streamlit): create tasks, see total/completed/pending metrics, sort, mark done.

## Requirements

- Python 3.11 or newer (required by `streamlit` 1.68)
- `streamlit` (only for the web dashboard), listed in `requirements.txt`

## Setup

```bash
git clone https://github.com/Luckyman112/SE_II_Project.git
cd SE_II_Project

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## Run

### CLI

```bash
python main.py
```

The CLI menu is in Russian. On Windows, if the console shows `UnicodeEncodeError`, enable UTF-8 output first:

```powershell
$env:PYTHONIOENCODING = "utf-8"
python main.py
```

Menu options:

| Key | Action |
|---|---|
| `1` | Add a simple task (title, description, priority) |
| `2` | Add a deadline task (also a due date `YYYY-MM-DD HH:MM`) |
| `3` | Add a recurring task (also an interval in days and a next run date `YYYY-MM-DD`) |
| `4` | List all tasks using the current sort strategy |
| `5` | Mark a task completed by ID (recurring tasks are rescheduled) |
| `6` | Delete a task by ID |
| `7` | Change the sort strategy: name, priority or due date |
| `8` | Save tasks to a JSON file |
| `9` | Load tasks from a JSON file (replaces the tasks in memory) |
| `0` | Exit |

Priority is an integer, where `1` is the highest.

Example list output:

```
---- All Tasks ----
[✓] (#1) Купить хлеб (Priority: 2)
[✗] (#2) Сдать отчёт (Priority: 1)  [Due: 2025-06-14 18:00]
-------------------
```

### Web dashboard

```bash
streamlit run app.py
```

Tasks in the dashboard live only for the browser session. They are not saved to disk yet (known defect D6).

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

GitHub Actions runs the same tests on every pull request and on `main`, with Python 3.11 and 3.14 (`.github/workflows/tests.yml`). Dependency versions are pinned in `requirements.txt` and `requirements-dev.txt`.

Tests marked `xfail` describe known defects (see `docs/ONBOARDING.md` §4). They are expected to fail until the defect is fixed. Once it is fixed, pytest reports them as failing too, as a reminder to remove the marker.

## Project structure

```
main.py                  CLI entry point
app.py                   Streamlit dashboard
task_manager.py          TaskManager: task list, sorting, notifications, save/load
models/                  ITask, Task and the three task types; notification publisher/subscriber
factories/task_factory.py   Factory Method for creating tasks
strategies/              Sort strategies (name, priority, date)
storage/file_storage.py  JSON persistence
utils/date_calc.py       Next run date calculation for recurring tasks
singletons/logger.py     Singleton logger
tests/                   pytest test suite
docs/                    Onboarding, requirements, architecture, plans
```

## Design

- **OOP:** `ITask` defines the task contract, `Task` holds the shared logic, and `SimpleTask`, `DeadlineTask` and `RecurringTask` extend it. `TaskManager` works only with `ITask`.
- **Factory Method:** `TaskFactory.create_task("simple" | "deadline" | "recurring", ...)` creates the right subclass.
- **Observer:** `NotificationPublisher` informs subscribers (for example `ConsoleSubscriber`) about due tasks.
- **Strategy:** `ISortStrategy` with `SortByName`, `SortByPriority`, `SortByDate`, swappable at runtime.
- **Singleton:** `Logger` has a single shared instance.

## Contributing

`main` is protected. Create a branch (`feature/...` or `fix/...`), open a pull request, get one approving review from your cross-review partner, then merge with a merge commit. Details are in [`docs/ONBOARDING.md`](docs/ONBOARDING.md).
