# H5 Drill: Rollback and Data Restoration

- **Executed by:** Jevgenijs Pitkevičs (did not write the runbook)
- **Issue:** #39
- **Follows:** `docs/operations/release-and-recovery.md`, sections 4, 5 and 7
- **Status:** Run on 2026-12-20 on Jevgenijs's own laptop (Windows, Python 3.11), separate from the team's shared computer and from any working copy, using fresh clones in `C:\temp\h5-drill`.

| | |
|---|---|
| Date, start and end time | 2026-12-20, 22:05–22:20 (15 min) |
| New version (being left) | `v0.2.0` |
| Previous version (rolled back to) | `v0.1.0` |
| Folder | `C:\temp\h5-drill` |

## A. Prepare the new version with data

```powershell
mkdir C:\temp\h5-drill
cd C:\temp\h5-drill
git clone https://github.com/Luckyman112/SE_II_Project.git new
cd new
git checkout v0.2.0
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

In the menu, create one task of each type, complete the simple one, edit the deadline one, save as `drill.json` (8), exit (0). Then:

```powershell
.venv\Scripts\python scripts/task_data.py backup drill.json
Get-FileHash drill.json, backups\*.json
```

| Step | Expected | Result |
|---|---|---|
| A1 New version starts | Menu is shown | As expected |
| A2 Tasks saved | `drill.json` has 3 tasks | As expected: one task of each type, the simple one completed, the deadline one edited |
| A3 Backup | Both hashes are equal | Backup created in `backups\`. Hashes were not written down |

## B. Application rollback (runbook section 4)

```powershell
cd C:\temp\h5-drill
git clone https://github.com/Luckyman112/SE_II_Project.git old
cd old
git checkout v0.1.0
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item ..\new\drill.json .\drill.json
.venv\Scripts\python main.py
```

In the menu: load `drill.json` (9), list the tasks (4).

| Step | Expected | Result |
|---|---|---|
| B1 Previous version starts | Menu is shown | As expected |
| B2 It reads the newer file | 3 tasks, same titles, dates and status as in A | As expected |
| B3 Time from start of B to a working list | Measured, no target yet | About 5 min, most of it clone and `pip install` |

## C. Data restoration (runbook section 5)

Damage the file on purpose, then restore it:

```powershell
cd C:\temp\h5-drill\new
Set-Content drill.json "{damaged"
.venv\Scripts\python scripts/task_data.py check drill.json
Get-ChildItem backups
.venv\Scripts\python scripts/task_data.py restore backups\<BACKUP NAME>.json drill.json
Get-FileHash drill.json, backups\*.json
.venv\Scripts\python main.py
```

| Step | Expected | Result |
|---|---|---|
| C1 Check finds the damage | An error, not "OK" | As expected |
| C2 Restore | The damaged file is kept as `drill.before-restore-<time>.json` | As expected |
| C3 Data is back | Hashes equal, 3 tasks in the list (9, then 4) | 3 tasks in the list. Hashes were not written down |

## D. Problems and unclear places in the runbook

Write down every command that did not work as written and every question you had to ask. These become issues.

| Problem | Issue |
|---|---|
| No command failed and no question had to be asked. | – |
| The drill compared the data by looking at the task list only; hashes in A3 and C3 were not recorded. Next time write them down, so the comparison is on record. | – |

## E. Conclusion

- Rollback worked: **yes**
- Restoration worked: **yes**
- Runbook can be followed without its author: **yes**

Afterwards: add one line to the log in runbook section 8 and delete `C:\temp\h5-drill`.
