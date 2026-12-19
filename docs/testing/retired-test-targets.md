# Retired Test Targets

A test target is something the team ran checks against. When it is retired, it is no longer used or shipped, but its history and its data stay reachable.

## `tasks.json` in the repository root (retired in H6, #42)

| | |
|---|---|
| What it was | A sample task file committed in Part I (D10). The onboarding startability check loaded it: `python main.py` → `9` `tasks.json` → `4` |
| Why retire it | It sits exactly where the application saves the user's own `tasks.json`. A user's real data could be overwritten by `git pull`, or committed by mistake. Since H4 the tests use dedicated fixtures in `tests/data/` |
| Replaced by | `tests/data/tasks-part1.json` (compatibility tests, PR #65) and `tests/data/tasks-part1-sample.json` |

**Data kept:** the file is moved unchanged to `tests/data/tasks-part1-sample.json`, and `tests/test_part1_sample.py` checks that it still loads with the same values.

**History kept:** removing a file in git does not remove its history. The original is reachable at any earlier commit:

```powershell
git log --oneline -- tasks.json
git show baseline-part1:tasks.json
git show v0.2.0:tasks.json
```

**Protection:** `/tasks.json` is in `.gitignore`, so a user's own task file in the project folder can no longer be committed.

**Not changed:** the application still saves to and loads from any file name the user enters, including `tasks.json`.
