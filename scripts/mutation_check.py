"""Test sensitivity check: put one known bug into a copy of the code, run the tests, repeat.

A bug ("mutant") is KILLED if at least one test fails, and SURVIVED if all tests pass.
The real working copy is never changed: every mutant runs in a temporary copy.

    python scripts/mutation_check.py

Results are recorded in docs/testing/h3-test-report.md.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (id, description, file, text to replace, replacement). Each text must occur exactly once.
MUTANTS = [
    ("M1", "priority 0 accepted", "task_manager.py", "priority < 1", "priority < 0"),
    ("M2", "True accepted as priority", "task_manager.py", " or isinstance(priority, bool)", ""),
    ("M3", "title not trimmed", "task_manager.py", "title = title.strip()", "pass"),
    ("M4", "completed tasks editable", "task_manager.py",
     "if task.is_completed():\n            raise", "if False:\n            raise"),
    ("M5", "title applied before the other fields are validated", "task_manager.py",
     "            title = title.strip()\n", "            title = title.strip()\n            task.set_title(title)\n"),
    ("M6", "due date accepted for any task type", "task_manager.py",
     "if not isinstance(task, DeadlineTask):", "if False:"),
    ("M7", "new priority not applied", "task_manager.py", "task.set_priority(priority)", "pass"),
    ("M8", "priority not saved", "storage/file_storage.py", '"priority": t.get_priority(),', '"priority": 1,'),
    ("M9", "saved IDs ignored on load (D5 back)", "storage/file_storage.py",
     "used_ids.add(task_id)\n        return task_id", "return None"),
    ("M10", "loading completes recurring tasks again (D11 back)", "storage/file_storage.py",
     't.restore_completed(item["is_completed"])\n                tasks.append(t)\n        return',
     'if item["is_completed"]: t.mark_completed()\n                tasks.append(t)\n        return'),
    ("M11", "CLI: empty title treated as a change", "main.py", "    if title:\n", "    if True:\n"),
    ("M12", "CLI: due date never asked", "main.py", "if isinstance(task, DeadlineTask):", "if False:"),
    ("M13", "CLI: 'updated' shown when nothing changed", "main.py", "    if not changes:\n        return\n", ""),
    ("M14", "Streamlit: changed priority never sent", "app.py",
     "if priority_label != current_label:", "if False:"),
    ("M15", "Streamlit: validation error not shown", "app.py", "            st.error(str(e))", "            pass"),
]


def run_mutant(old: str, new: str, file: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "src"
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache"))
        path = work / file
        text = path.read_text(encoding="utf-8")
        if text.count(old) != 1:
            return "NOT APPLIED (code changed, update the mutant)"
        path.write_text(text.replace(old, new), encoding="utf-8")
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                                cwd=work, capture_output=True, text=True)
        summary = result.stdout.strip().splitlines()[-1]
        return ("KILLED" if result.returncode else "SURVIVED") + f" ({summary})"


def main() -> int:
    survived = 0
    for mid, desc, file, old, new in MUTANTS:
        outcome = run_mutant(old, new, file)
        survived += outcome.startswith("SURVIVED")
        print(f"{mid:4} {desc:55} {outcome}")
    print(f"\n{len(MUTANTS) - survived} of {len(MUTANTS)} mutants killed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
