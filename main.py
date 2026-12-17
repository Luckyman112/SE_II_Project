# main.py
import sys
from datetime import datetime, timedelta
from task_manager import TaskManager
from factories.task_factory import TaskFactory
from strategies.sort_by_name import SortByName
from strategies.sort_by_priority import SortByPriority
from strategies.sort_by_date import SortByDate
from models.deadline_task import DeadlineTask
from models.errors import DataFileError, TaskNotFoundError, ValidationError

DATE_FORMAT = "%Y-%m-%d %H:%M"


def show_tasks_to_choose(manager: TaskManager, only_open: bool, write=print) -> bool:
    """List the tasks with their IDs before an ID is asked (ADR 002). Returns False if there are none."""
    tasks = [t for t in manager.get_all_tasks() if not (only_open and t.is_completed())]
    if not tasks:
        write("Нет открытых задач." if only_open else "Нет задач.")
        return False
    for t in tasks:
        write(t.get_info())
    return True


def edit_task_cli(manager: TaskManager, read=input, write=print) -> None:
    """Menu item 10. Flow: docs/ui/edit-task-flow.md. Validation lives in TaskManager.edit_task."""
    raw_id = read("Task ID: ").strip()
    try:
        task_id = int(raw_id)
    except ValueError:
        write(f"Task #{raw_id} not found.")
        return

    try:
        # No fields passed: only checks that the task exists and is open (contract C5, C6, C10).
        manager.edit_task(task_id)
    except (TaskNotFoundError, ValidationError) as e:
        write(str(e))
        return

    task = next(t for t in manager.get_all_tasks() if t.get_id() == task_id)
    changes = {}

    title = read(f"Title [{task.get_title()}]: ").strip()
    if title:
        changes["title"] = title

    priority = read(f"Priority (1 = highest) [{task.get_priority()}]: ").strip()
    if priority:
        try:
            changes["priority"] = int(priority)
        except ValueError:
            write("Priority must be a whole number of 1 or more.")
            return

    if isinstance(task, DeadlineTask):
        current = task.get_due_date().strftime(DATE_FORMAT)
        due = read(f"Due date (YYYY-MM-DD HH:MM) [{current}]: ").strip()
        if due:
            try:
                changes["due_date"] = datetime.strptime(due, DATE_FORMAT)
            except ValueError:
                write("Use the format YYYY-MM-DD HH:MM.")
                return

    if not changes:
        return
    try:
        manager.edit_task(task_id, **changes)
    except (TaskNotFoundError, ValidationError) as e:
        write(str(e))
        return
    write(f"Task #{task_id} updated.")


def load_tasks_cli(manager: TaskManager, read=input, write=print) -> None:
    """Menu item 9. If the file cannot be loaded, the current tasks stay as they are."""
    fname = read("Имя файла для загрузки: ").strip()
    try:
        manager.load_from_file(fname)
    except DataFileError as e:
        write(f"Cannot load {fname}: {e}")
        return
    except OSError:
        write(f"Cannot open file '{fname}'.")
        return
    write(f"\nЗадачи загружены из {fname}.\n")


def print_menu():
    print()
    print("=== TASK MANAGEMENT SYSTEM ===")
    print("1) Добавить простую задачу")
    print("2) Добавить задачу с дедлайном")
    print("3) Добавить повторяющуюся задачу")
    print("4) Показать все задачи")
    print("5) Отметить задачу как выполненную")
    print("6) Удалить задачу")
    print("7) Изменить стратегию сортировки")
    print("8) Сохранить задачи в файл")
    print("9) Загрузить задачи из файла")
    print("10) Edit task")
    print("0) Выход")
    print("==============================\n")

def main():
    manager = TaskManager()

    while True:
        manager.check_notifications()
        print_menu()
        choice = input("Выберите пункт: ").strip()

        if choice == "1":
            title = input("Название задачи: ").strip()
            desc = input("Описание (можно пусто): ").strip()
            pr = int(input("Приоритет (1 = самый высокий, больше = ниже): ").strip())
            task = TaskFactory.create_task("simple", title=title, description=desc, priority=pr)
            manager.add_task(task)
            print()
            print("SimpleTask добавлена.\n")

        elif choice == "2":
            title = input("Название задачи: ").strip()
            desc = input("Описание (можно пусто): ").strip()
            pr = int(input("Приоритет (1 = самый высокий): ").strip())
            due_str = input("Дедлайн (YYYY-MM-DD HH:MM): ").strip()
            due_dt = datetime.strptime(due_str, "%Y-%m-%d %H:%M")
            task = TaskFactory.create_task("deadline", title=title, description=desc, priority=pr, due_date=due_dt)
            manager.add_task(task)
            print()
            print("DeadlineTask добавлена.\n")

        elif choice == "3":
            title = input("Название задачи: ").strip()
            desc = input("Описание (можно пусто): ").strip()
            pr = int(input("Приоритет (1 = самый высокий): ").strip())
            interval = int(input("Интервал повтора (дней): ").strip())
            next_run_str = input("Следующая дата запуска (YYYY-MM-DD): ").strip()
            next_run_dt = datetime.strptime(next_run_str, "%Y-%m-%d")
            task = TaskFactory.create_task(
                "recurring",
                title=title, description=desc, priority=pr,
                interval_days=interval, next_run=next_run_dt
            )
            manager.add_task(task)
            print()
            print("RecurringTask добавлена.\n")

        elif choice == "4":
            manager.list_tasks()

        elif choice == "5":
            if not show_tasks_to_choose(manager, only_open=True):
                continue
            tid = int(input("ID задачи для отметки выполненной: ").strip())
            ok = manager.mark_task_completed(tid)
            print()
            print("Задача помечена как выполненная." if ok else "Задача не найдена или уже выполнена.", "\n")

        elif choice == "6":
            if not show_tasks_to_choose(manager, only_open=False):
                continue
            tid = int(input("ID задачи для удаления: ").strip())
            ok = manager.remove_task(tid)
            print()
            print("Задача удалена." if ok else "Задача не найдена.", "\n")

        elif choice == "7":
            print("1) Сортировать по имени")
            print("2) Сортировать по приоритету")
            print("3) Сортировать по дате дедлайна")
            s_choice = input("Выберите стратегию: ").strip()
            if s_choice == "1":
                manager.set_sort_strategy(SortByName())
            elif s_choice == "2":
                manager.set_sort_strategy(SortByPriority())
            elif s_choice == "3":
                manager.set_sort_strategy(SortByDate())
            else:
                print()
                print("Неверный выбор, оставляем текущее.\n")
            print()
            print("Стратегия изменена.\n")

        elif choice == "8":
            fname = input("Имя файла для сохранения (например, tasks.json): ").strip()
            manager.save_to_file(fname)
            print()
            print(f"Задачи сохранены в {fname}.\n")

        elif choice == "9":
            load_tasks_cli(manager)

        elif choice == "10":
            if show_tasks_to_choose(manager, only_open=True):
                edit_task_cli(manager)
            print()

        elif choice == "0":
            print()
            print("Выход из программы. Пока!")
            sys.exit(0)

        else:
            print()
            print("Неверный выбор. Попробуйте снова.\n")

if __name__ == "__main__":
    main()
