# Acceptance Check: v0.2.0

- **Issue:** #38
- **Run by / date:** Sergejs Kravecs, 2026-12-20
- **Commit:** `060d52e` (tag `v0.2.0`)

Acceptance has two parts. Most requirements are already checked by automated tests on every PR; running them on the released tag shows they hold for this exact version. A short manual check then confirms what tests cannot see: that a person can actually use the program.

## 1. Automated checks on the release

```powershell
git checkout v0.2.0
C:\temp\release-v020\Scripts\python -m pytest -q
git checkout main
```

**Result:** `156 passed, 1 xfailed` (Python 3.11, clean checkout of the tag). Sergejs ran the command; its output was not kept, so the number was taken from a second run of the same command on the same tag. The one expected failure is D4 (description is not saved), a known issue.

| Req | What is checked | Automated tests |
|---|---|---|
| R1 | Change title, priority, due date | `test_requirements_edit.py::test_r1_*`, `test_cli_edit.py::test_scenario1/3_*`, `test_streamlit_edit.py::test_change_*` |
| R2 | Only changed fields change | `test_r2_*`, `test_cli_edit.py::test_scenario2_*` |
| R3 | Invalid input gives a clear message | `test_r3_*`, `test_cli_edit.py::test_scenario4/5_*`, `test_streamlit_edit.py::test_empty_title_*` |
| R4 | A rejected edit changes nothing | `test_r4_*`, `test_edit_task.py::test_c11_*`, `test_invariants.py` |
| R5 | Completed tasks cannot be edited | `test_r5_*`, `test_cli_edit.py::test_scenario6_*`, `test_streamlit_edit.py::test_completed_task_*` |
| R6 | Edits survive save and load | `test_r6_*`, `test_integration_cli.py` (two real runs of the program) |
| R7 | Same rules in CLI and Streamlit | `test_cli_edit.py`, `test_streamlit_edit.py` |
| R8 | Wrong CLI input does not crash | `test_cli_edit.py::test_invalid_*`, `test_scenario5_*` |
| Trust boundary | Damaged, missing or unnamed file gives a message, tasks stay | `test_trust_boundary.py` |
| Compatibility | Files from Part I and v0.1.0 load | `test_compatibility.py` |
| ADR 002 | Tasks listed before an ID is asked | `test_cli_task_choice.py` (E1–E4) |

## 2. Manual check

Run the released version as a user: `C:\temp\release-v020\Scripts\python main.py` (set `$env:PYTHONIOENCODING = "utf-8"` first) and `C:\temp\release-v020\Scripts\python -m streamlit run app.py`.

| # | Do | Expected | Result |
|---|---|---|---|
| M1 | CLI: create a task (1), edit it (10): change the title | The task list is shown before the ID is asked; "Task #1 updated." | OK |
| M2 | CLI: save (8) as `acc.json`, exit (0), start again, load (9) `acc.json`, list (4) | The edited title is still there | OK |
| M3 | Streamlit: create a task, Edit, clear the title, Save | "Title cannot be empty." and the task is unchanged | OK |

## Decision

**Accepted** by Sergejs Kravecs on 2026-12-20. All automated checks pass on the tag and M1–M3 behave as expected.

Accepted with the known issues listed in `CHANGELOG.md` for 0.2.0: D1 and D3 (wrong input when creating a task and a non-UTF-8 console still crash the CLI), D4 (description is not saved), D6 and D7 (the Streamlit UI does not save tasks, has no delete and no sort by due date). None of them affects editing, which is what this release delivers.
