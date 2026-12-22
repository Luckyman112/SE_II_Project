# Changelog

All notable changes are listed here. Versions follow [Semantic Versioning](https://semver.org/).
The Part I end state is tagged `baseline-part1`.

## [Unreleased]

### Changed
- The CLI edit prompt explains the priority scale: "Priority (1 = highest)" (PR #67, feedback #60)
- D10: the Part I sample `tasks.json` is no longer in the repository root; it is kept as `tests/data/tasks-part1-sample.json` and `/tasks.json` is git-ignored (PR #69)

### Added
- Every pull request is checked for the base branch, a linked issue and leftover placeholders (`scripts/check_pr.py`, PR #68)
- Handover document with a regression check (`docs/HANDOVER.md`, PR #72)

## [0.2.0] - 2026-12-16

Improvement chosen from v0.1.0 feedback, safer loading of task files, and more tests.

### Added
- The CLI lists the tasks with their IDs before asking for an ID in "complete", "delete" and "edit" (ADR 002, PR #61, PR #63). Chosen from v0.1.0 feedback (#58, #59, #60)
- Tests: state invariants over every sequence of 4 operations (PR #56), Streamlit edit form (PR #62), files from Part I and v0.1.0 (PR #65), the CLI end to end with a real file (PR #65)

### Fixed
- D2: a missing or empty file name no longer crashes the CLI when loading (PR #64)

### Changed
- Task files are checked when loaded. Invalid content gives a clear error and the current tasks stay; unknown task types are no longer dropped silently (PR #64)

### Known issues
- D1, D3: wrong input when creating a task, and a non-UTF-8 console, still crash the CLI
- D4: task description is not saved
- D6, D7: the Streamlit UI does not save tasks, has no delete and no sort by due date

### Data compatibility
The file format is unchanged. v0.2.0 loads files from Part I and v0.1.0, and v0.1.0 loads files written by v0.2.0.

## [0.1.0] - 2026-12-14

First SE II release: editing existing tasks, with tests and CI.

### Added
- Edit an existing task: title, priority and due date, in the CLI (menu item 10) and the Streamlit UI (#2, PR #21, PR #48)
- Behaviour contract and architecture decision for editing: ADR 001 (PR #9), UI flow (PR #46), requirements R1–R8 (PR #24)
- Automated tests with pytest: baseline (PR #20), editing contract C1–C11 (#17), requirements R1–R6 (#26), CLI (#27)
- GitHub Actions running the tests on Python 3.11 and 3.14 for every pull request (PR #22)
- Release and recovery runbook (PR #25) and the **Release feedback** issue template (PR #24)
- Backup, check and restore script for task data, `scripts/task_data.py` (PR #52)

### Fixed
- D5: task IDs no longer change after saving and loading (PR #11)
- D11: loading a file no longer moves the next run date of completed recurring tasks (PR #47)
- D9: README setup instructions (PR #3)

### Changed
- Python 3.11 or newer is required; dependency versions are pinned (PR #22)
- Storage and sorting read tasks through public getters only (PR #44)

### Known issues
- D1–D3: some invalid input in older CLI menu items (1–9) still crashes the program
- D4: task description is not saved
- D6: the Streamlit UI does not save tasks to a file
- D7: the Streamlit UI has no delete and no sort by due date

### Data compatibility
`tasks.json` files written by the Part I version still load. Tasks without a saved ID get a new one.
