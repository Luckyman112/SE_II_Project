# H3 Test Report: Edit an Existing Task

- **Owner:** Andris Zaicevs (testing)
- **Issue:** #28
- **Feature:** edit an existing task (#2), requirements R1–R8 (`docs/requirements/feature_edit_task.md`), contract C1–C11 (ADR 001)
- **Measured on:** `main` with the contract tests (#17), requirement tests (#26), CLI tests (#27) and the backup script tests (#36) merged
- **Environment:** Windows 11, Python 3.14, pytest 9.2.0, pytest-cov 7.1.0

## 1. Result

96 passed, 1 xfailed. The xfail is D4 (description not saved), a known defect kept visible with `xfail(strict=True)`.

## 2. Requirements to tests

| Req | What | Tests | Status |
|---|---|---|---|
| R1 | Change title, priority, due date | `test_requirements_edit.py::test_r1_*`, `test_edit_task.py::test_c1..c4_*`, `test_cli_edit.py::test_scenario1/3_*` | Covered |
| R2 | Only changed fields change | `test_r2_*`, `test_c5_*`, `test_other_tasks_are_not_touched`, `test_cli_edit.py::test_scenario2_*` | Covered |
| R3 | Invalid input rejected with a clear message | `test_r3_*`, `test_c6..c9_*`, `test_cli_edit.py::test_scenario4/5_*`, `test_invalid_due_date` | Covered |
| R4 | Rejected edit changes nothing | `test_r4_*`, `test_c11_*`, `test_invalid_priority_keeps_a_valid_new_title_unapplied` | Covered |
| R5 | Completed tasks cannot be edited | `test_r5_*`, `test_c10_*`, `test_cli_edit.py::test_scenario6_*` | Covered (CLI and domain). Streamlit hides the button: **not tested** |
| R6 | Edits survive save and load | `test_r6_*`, `test_edit_task.py::test_edited_task_survives_save_and_load` | Covered |
| R7 | Same rules in CLI and Streamlit | `test_cli_edit.py` (CLI side) | **Partly**: Streamlit side not tested |
| R8 | Wrong CLI input never crashes | `test_cli_edit.py::test_scenario4/5_*`, `test_invalid_due_date` | Covered for menu item 10 only |

## 3. Coverage

Command:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest --cov=. --cov-branch --cov-report=term-missing
```

| File | Statements + branches covered | Not covered |
|---|---|---|
| `task_manager.py` | 93% | `set_sort_strategy`, `list_tasks` (printing only) |
| `storage/file_storage.py` | 97% | Unknown `type` values: skipped silently on save and on load |
| `models/*` | 70–100% | `get_info()` text of deadline and recurring tasks; abstract methods in `itask.py` |
| `scripts/task_data.py` | 95% | Command-line output branches |
| `main.py` | 34% | Everything except `edit_task_cli`: the menu loop and items 1–9 |
| `app.py` | **0%** | The whole Streamlit UI, including the edit form |
| `singletons/logger.py` | 0% | Not used by the application |
| **Total** | **76%** | |

`edit_task_cli` (menu item 10) and `TaskManager.edit_task` are fully covered.

## 4. Test sensitivity

Coverage only shows that code ran, not that a test would notice a bug. To check that, `scripts/mutation_check.py` puts one known bug at a time into a temporary copy of the code and runs all tests. The working copy is never changed.

```powershell
python scripts/mutation_check.py
```

| ID | Bug put in | Result | Failing tests |
|---|---|---|---|
| M1 | priority 0 accepted | Killed | 5 |
| M2 | `True` accepted as priority | Killed | 1 |
| M3 | title not trimmed | Killed | 1 |
| M4 | completed tasks editable | Killed | 3 |
| M5 | title applied before the other fields are validated | Killed | 3 |
| M6 | due date accepted for any task type | Killed | 2 |
| M7 | new priority not applied | Killed | 8 |
| M8 | priority not saved | Killed | 3 |
| M9 | saved IDs ignored on load (D5 back) | Killed | 5 |
| M10 | loading completes recurring tasks again (D11 back) | Killed | 2 |
| M11 | CLI: empty title treated as a change | Killed | 5 |
| M12 | CLI: due date never asked | Killed | 5 |
| M13 | CLI: "updated" shown when nothing changed | Killed | 1 |
| M14 | Streamlit: changed priority never sent | **Survived** | 0 |
| M15 | Streamlit: validation error not shown | **Survived** | 0 |

**13 of 15 killed.** Every bug in the domain, storage and CLI was caught. Both survivors are in the Streamlit UI, which no test runs.

Weak spots seen while doing this:
- M2, M3 and M13 are each caught by only one test. Removing that test would hide the bug.
- The rule from M5 (all-or-nothing edits) is the one most likely to break in a refactor, and three tests protect it.

## 5. Structural gaps and what we do about them

| Gap | Risk | Action |
|---|---|---|
| Streamlit edit form untested (R5, R7; M14, M15 survive) | A UI bug ships unnoticed | Candidate for H4: tests with `streamlit.testing.v1.AppTest` |
| CLI menu items 1–9 untested | D1–D3 crashes stay | Backlog; fixing D1–D3 should come with tests |
| Unknown task `type` skipped silently on load | A damaged or newer file loses tasks without a warning | H5 trust boundary (#37) |
| Description not saved (D4) | Data loss | Known issue, `xfail` test ready |

## 6. Verdict for v0.1.0

The edit feature meets R1–R6 and R8 for the CLI, with tests that catch every planted bug outside the Streamlit UI. R7 is only verified for the CLI; the Streamlit form was checked by hand in the PR #48 review. Release `v0.1.0` can go ahead, with the Streamlit gap listed as a known limitation.
