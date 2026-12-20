# Release and Recovery Runbook

- **Owner:** Sergejs Kravecs (delivery coordination)
- **Used in:** H3 (early release), H5 (operational release, rollback, data restoration)

This runbook says how a version is released, how to go back to the previous version, and how to restore task data. Every step is a command that anyone in the team can run. Each real run is recorded in the log at the end, with the date and who ran it.

## 1. What a release is

A release is an annotated git tag `vMAJOR.MINOR.PATCH` on `main`, plus a GitHub Release with notes from `CHANGELOG.md`.

| What | Where |
|---|---|
| Application code | git tag `vX.Y.Z` |
| Dependencies | pinned in `requirements.txt` at that tag |
| User data | `tasks.json` (or the file name the user chose). **Not** in git: it belongs to the user. |

Version numbers:
- **PATCH** (`0.1.1`): bug fix, same data format
- **MINOR** (`0.2.0`): new feature; old data files still load
- **MAJOR** (`1.0.0`): old data files may need migration

## 2. Release checklist

Run from an up-to-date `main`:

```powershell
git checkout main
git pull
```

1. All PRs planned for the release are merged, and CI on `main` is green.
2. Tests pass in a **clean** environment:
   ```powershell
   py -3.11 -m venv C:\temp\release-check
   C:\temp\release-check\Scripts\python -m pip install -r requirements-dev.txt
   C:\temp\release-check\Scripts\python -m pytest
   ```
3. Smoke test by hand: `python main.py` (create, edit, save, load) and `streamlit run app.py` (create, edit).
4. In `CHANGELOG.md`, rename `[Unreleased]` to `[X.Y.Z] - YYYY-MM-DD` and merge that change through a PR.
5. Tag and push. Tags are not covered by the `main` ruleset, so the coordinator does this after the PR is merged:
   ```powershell
   git pull
   git tag -a vX.Y.Z -m "Release vX.Y.Z"
   git push origin vX.Y.Z
   ```
6. On GitHub: **Releases → Draft a new release → tag `vX.Y.Z`**, paste the CHANGELOG section, publish.
7. Announce in Discord with the release link and ask for feedback through the **Release feedback** issue template.

## 3. Data backup

Before installing a new version, back up the task file:

```powershell
python scripts/task_data.py backup tasks.json
```

This writes `backups/tasks-YYYYMMDD-HHMMSS.json`, but only if `tasks.json` loads with the application's own loader, so a damaged file is never mistaken for a good backup. The backup is a plain copy and can be opened in any editor. `backups/` is ignored by git: it holds user data.

To check any data file without changing it:

```powershell
python scripts/task_data.py check backups/tasks-YYYYMMDD-HHMMSS.json
```

## 4. Rollback of the application

Use when a new version misbehaves and the previous one worked.

1. Note the version you are leaving and why (open an issue with the `bug` label).
2. Check out the previous release in a **separate folder**, so the working copy and the data are not touched:
   ```powershell
   git clone https://github.com/Luckyman112/SE_II_Project.git C:\temp\rollback
   cd C:\temp\rollback
   git checkout vPREVIOUS
   py -3.11 -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```
3. Run the previous version against a **copy** of the user's data:
   ```powershell
   Copy-Item <path-to-user>\tasks.json .\tasks.json
   .venv\Scripts\python main.py
   ```
   Load `tasks.json` (menu `9`) and list the tasks (`4`).
4. Expected result: the previous version starts and the tasks load. If the newer version changed the data format, see §6.

Rolling back never rewrites `main` history. If the bad change must leave `main`, revert it through a normal PR (`git revert <merge-commit>`).

## 5. Data restoration

Use when the task file is damaged or lost.

1. Find the newest good backup:
   ```powershell
   Get-ChildItem backups | Sort-Object Name
   python scripts/task_data.py check backups/tasks-YYYYMMDD-HHMMSS.json
   ```
2. Restore it:
   ```powershell
   python scripts/task_data.py restore backups/tasks-YYYYMMDD-HHMMSS.json tasks.json
   ```
   The damaged file is kept as `tasks.before-restore-<time>.json` for analysis. A backup that does not load is refused, and `tasks.json` is not touched.
3. Start the application, load `tasks.json`, and compare the task list with what the user expects.
4. Anything added after the backup is lost. Write down what is missing in the issue.

## 6. Data compatibility rules

- A new version must load files written by the previous version (tests in `tests/test_storage.py` cover old files without IDs).
- A new field must be optional when loading, with a sensible default.
- If an older version cannot read a newer file, the release notes must say so, and the rollback in §4 must use a backup made **before** the upgrade.

## 7. Isolated environment (H5)

For H5 the rollback (§4) and restoration (§5) are executed in a folder outside the team's working copies, for example `C:\temp\h5-drill`, using fresh clones and copies of data. Nothing in the members' folders or in the real `tasks.json` is changed during the drill.

## 8. Log of real runs

| Date | What | Version | Run by | Result / link |
|---|---|---|---|---|
| 2026-12-14 | Release (section 2) | `v0.1.0` | Sergejs | Tests passed in a clean Python 3.11 environment, Streamlit create and edit checked by hand (#29). [Release](https://github.com/Luckyman112/SE_II_Project/releases/tag/v0.1.0) |
| 2026-12-20 | Release and acceptance (section 2) | `v0.2.0` | Sergejs | Accepted, see docs/operations/acceptance-v0.2.0.md (#38) |
| 2026-12-20 | Rollback and restoration drill (sections 4, 5, 7) | `v0.2.0` → `v0.1.0` | Jevgenijs | See docs/operations/h5-drill.md (#39) |
