# Handover

For whoever takes over this project after the SE II course. Read this first, then `README.md`.

- **Prepared by:** Sergejs Kravecs (delivery), with the team
- **Issue:** #41
- **State at handover:** `main` at `4698ab8` (2026-12-22); last release `v0.2.0`, see GitHub releases and `CHANGELOG.md`

## 1. What the system is

A task manager with a command-line interface (`main.py`) and a Streamlit web dashboard (`app.py`). Tasks can be simple, have a deadline, or repeat. They are saved to a JSON file that the user names.

## 2. Start in 10 minutes

```powershell
git clone https://github.com/Luckyman112/SE_II_Project.git
cd SE_II_Project
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
$env:PYTHONIOENCODING = "utf-8"     # the CLI menu is in Russian (D3)
.venv\Scripts\python main.py
.venv\Scripts\python -m streamlit run app.py
```

Python 3.11 or newer is needed (`streamlit` 1.68).

## 3. Where things are

| Need | Look at |
|---|---|
| Code structure and design patterns | `README.md`, sections "Project structure" and "Design" |
| What editing must do | `docs/requirements/feature_edit_task.md` (R1–R8), `docs/decisions/001-task-editing.md` (contract C1–C11) |
| Why the CLI lists tasks before asking for an ID | `docs/decisions/002-h4-improvement.md`, based on `docs/feedback/v0.1.0.md` |
| What a task file may contain | `docs/architecture/trust_boundary.md` |
| Release, backup, rollback, restore | `docs/operations/release-and-recovery.md` |
| How well the tests catch bugs | `docs/testing/h3-test-report.md`, `python scripts/mutation_check.py` |
| Files from older versions that must keep loading | `tests/data/`, `tests/test_compatibility.py` |
| What was retired and where it went | `docs/testing/retired-test-targets.md` |
| Team process, roles, AI policy | `docs/ONBOARDING.md` |

## 4. Rules that protect the user's data

1. Every version must load files from Part I and all earlier releases. Never edit the files in `tests/data/`; add a new one when the format changes.
2. Loading is all-or-nothing: an invalid file changes nothing in memory.
3. A user's `tasks.json` is never committed (`.gitignore`).
4. Before an upgrade: `python scripts/task_data.py backup tasks.json`.

## 5. How to change something safely

1. Open an issue, branch from `main`, open a PR into `main`.
2. CI runs the tests on Python 3.11 and 3.14 and checks the PR description (`scripts/check_pr.py`). Both must be green.
3. One approving review is required. The merge text names the person who really approved.
4. For a release, follow `docs/operations/release-and-recovery.md` section 2.

## 6. Known issues and risks

| Item | Effect | Suggested next step |
|---|---|---|
| D1 | Wrong input when creating a task crashes the CLI | Ask again instead of crashing, like the edit flow does |
| D3 | The Russian menu crashes on a cp1252 console | Set UTF-8 output at start, or one interface language (feedback F3) |
| D4 | Task description is not saved | Add an optional field; old files must still load |
| D6, D7 | Streamlit does not save, has no delete and no date sort | Feedback F6 asked for delete |
| `main.py` | Only partly covered by tests (menu items 1–9) | Add tests together with the D1 fix |
| Notifications | `check_notifications` prints to the console and has no tests | Test with a fake subscriber |

Open feedback not yet acted on: F2 (look), F3 (two languages), F5 partly (the edit prompt now explains the scale, the create prompt already did), F6 (delete), F7 (description).

## 7. Regression check at handover

Run on `main` after the last H6 change, in a clean environment, and record the real result.

```powershell
py -3.11 -m venv C:\temp\handover-check
C:\temp\handover-check\Scripts\python -m pip install -r requirements-dev.txt
C:\temp\handover-check\Scripts\python -m pytest --cov=. --cov-branch
C:\temp\handover-check\Scripts\python scripts/mutation_check.py
```

| Date | Commit | Tests | Coverage | Mutants caught | Manual CLI and Streamlit check | Run by |
|---|---|---|---|---|---|---|
| 2026-12-22 | `4698ab8` (`main` after PR #71) | 170 passed, 1 xfailed (D4) | 92% | 15 of 15 | OK: CLI edit shows "Priority (1 = highest)" and "Task #1 updated."; Streamlit edit saves the new title | Sergejs |

Compared with the H3 run in `docs/testing/h3-test-report.md` (96 passed, 76%, 13 of 15), measured the same way (`--cov=. --cov-branch`): every number went up, nothing went down.

| | H3 | Handover | Why it changed |
|---|---|---|---|
| Tests | 96 | 170 | Streamlit, CLI task choice, invariants, compatibility, integration, trust boundary and PR check tests were added in H4–H6 |
| Coverage | 76% | 92% | `app.py` 0% → 83%, `main.py` 34% → 70% |
| Mutants caught | 13 of 15 | 15 of 15 | M14 and M15 (Streamlit) are now caught by `tests/test_streamlit_edit.py` |

Still not covered: `singletons/logger.py` (0%, not used), the menu loop in `main.py`, and the Streamlit parts outside the edit form.
