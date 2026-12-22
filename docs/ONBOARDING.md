# Team Onboarding — SE II Project

## 1. Selected project and baseline

| Item | Value |
|---|---|
| Selected Part I project | Task Management System (`task-manager-cli`) |
| Original repository | https://github.com/Luckyman112/task-manager-cli |
| Team repository | https://github.com/Luckyman112/SE_II_Project |
| Baseline commit | `3361942` — "Add final report for AI-Native Task Management System" (2026-06-04) |
| Baseline tag | `baseline-part1` (annotated, points to `3361942`) |
| History | Full Part I history (18 commits) imported unchanged; `main` is protected against force pushes and deletion, so the baseline stays reachable. |

Only one Part I project was taken over. Other members' Part I projects are not merged in.

## 2. Inherited features (at baseline)

- **Task types** via Factory Method: `SimpleTask`, `DeadlineTask`, `RecurringTask`.
- **CLI** (`main.py`): create, list, mark complete, delete, change sort strategy, save to / load from JSON.
- **Sorting** via Strategy: by name, priority, due date.
- **Deadline notifications** via Observer: console message when a deadline is within one hour or already passed.
- **Recurring tasks**: completing one reschedules it (`utils/date_calc.py`).
- **Persistence**: JSON file storage (`storage/file_storage.py`).
- **Logger** via Singleton (`singletons/logger.py`).
- **Web UI** (`app.py`, Streamlit): create tasks, metrics (total / completed / pending), list sorted by name or priority, mark done.
- **Docs**: `README.md`, `DESIGN.md`, `AGENTS.md`, `Final_report.md`, `docs/` (requirements, architecture flow, roadmap, PM approach).

## 3. Baseline startability check

| Check | Command | Result |
|---|---|---|
| Python version | `python --version` | 3.14.2 |
| Modules import | `python -c "import task_manager"` | OK |
| CLI starts, load, list, exit | `python main.py` → `9` `tasks.json` → `4` → `0` | OK (needs a UTF-8 console, see D3) |
| Streamlit UI | `pip install -r requirements.txt` then `streamlit run app.py` | OK, dashboard opens (verified by Andris in PR #1 review) |

## 4. Known defects and gaps (at baseline)

| ID | Defect / gap | Where | Severity |
|---|---|---|---|
| D1 | Non-integer priority input crashes the CLI (`ValueError` from `int()`). Same for malformed dates and IDs. | `main.py` | High |
| D2 | Empty or missing file name on load crashes the CLI (`FileNotFoundError`). | `main.py`, `storage/file_storage.py` | Medium |
| D3 | On a Windows console using cp1252, the Russian menu text crashes with `UnicodeEncodeError`. | `main.py` | Medium |
| D4 | Task description is not saved to JSON, so it is lost after save + load. | `storage/file_storage.py` | Medium |
| D5 | Task IDs are not persisted. Loading assigns new IDs from a global counter, so IDs change between sessions. | `models/task.py`, `storage/file_storage.py` | Medium |
| D6 | The Streamlit UI keeps tasks only in session memory. There is no save/load, so data is lost on restart. | `app.py` | Medium |
| D7 | The Streamlit UI has no delete and no sort by due date, unlike the CLI. | `app.py` | Low |
| D8 | No automated tests and no CI. | — | High (prerequisite) |
| D9 | README says "standard library only", but `requirements.txt` needs `streamlit`. Install steps are outdated. | `README.md` | Low |
| D10 | `tasks.json` with sample user data is committed to the repository. | repo root | Low |
| D11 | Loading a completed `RecurringTask` calls `mark_completed()`, which moves its next run date forward. Loading a file changes the data. Found during D5 work. | `storage/file_storage.py`, `models/recurring_task.py` | Medium |

**Prerequisite repairs before feature scope grows:** D8 (basic test harness) and D9 (correct setup instructions). D1, D2 and D3 are candidates for the first fixes.

**Fixed so far:** D2 (PR #64), D5 (PR #11), D8 (PR #20, PR #22), D9 (PR #3), D10 (PR #69), D11 (PR #47). The table above stays as the baseline record. Progress is tracked in issues.

## 5. Members, accounts and roles

The course roles are architecture, frontend/client, backend/domain, testing and delivery coordination. AI tools hold no role.

| Member | GitHub | Role |
|---|---|---|
| Sergejs Kravecs | @Luckyman112 | Architecture + delivery coordination (ADRs, contracts, releases, repo settings) |
| Aleksandrs Ahilcenoks | @aleksandrsahilcenoks | Backend/domain (models, storage, business logic) |
| Andris Zaicevs | @l0ck3r4c0d3 | Testing + CI (test harness, requirement-derived tests, checks) |
| Jevgenijs Pitkevičs | @Snortpickle | Frontend/client (CLI + Streamlit) |

### Cross-review pairs

Reviews form a ring, so every member reviews exactly one other member and is reviewed by exactly one:

| PR author | Reviewer |
|---|---|
| Sergejs | Andris |
| Andris | Aleksandrs |
| Aleksandrs | Jevgenijs |
| Jevgenijs | Sergejs |

```
Sergejs ──reviews──▶ Jevgenijs ──reviews──▶ Aleksandrs ──reviews──▶ Andris ──reviews──▶ Sergejs
```

Each PR needs one approval from the listed reviewer before merge. If the reviewer is unavailable for more than 2 days, any other member may review, and the PR description says so.

## 6. Working agreement

- **Branching:** `main` is protected. Work goes in `feature/<area>-<short-name>` or `fix/<id>-<short-name>` branches and is merged through a PR with 1 approval and all conversations resolved.
- **Merging:** use a merge commit (not squash), so individual authorship stays visible. After approval, the author or the delivery coordinator merges. Merge commit format:

  ```text
  Merge PR #<n>: <PR title>

  Author: <Name> (@<login>)
  Reviewed-by: <Name> (@<login>)

  Closes #<issue>
  ```

  Delete the branch after merging.
- **Issues:** every PR links its issue (`Closes #N`). Issues and PRs share one number sequence, so always copy the number from the created issue instead of guessing it.
- **PR hygiene:** the author assigns themselves, requests the reviewer from §5, and sets a label and the current milestone (H1–H6).
- **Communication:** team Discord server for daily coordination. Anything that must be traceable (decisions, review feedback, task scope) goes into GitHub issues and PRs, not only Discord. Decisions that affect architecture are recorded as ADRs in `docs/decisions/`.

## 7. Secret and data policy

- No secrets (tokens, passwords, API keys) in the repository. Local configuration goes in `.env`, which is already in `.gitignore`.
- SSH keys and account credentials stay personal and are never shared in the repo, issues or PRs.
- Real personal data never goes into committed files. Test data is synthetic. `tasks.json` will be replaced with a fixture (see D10).
- No secrets or personal data are pasted into AI tools (see §8).

## 8. AI tool usage policy (SE II)

AI tools hold no team role. Each member owns, understands and can explain every change they submit.

**Allowed, as an assistant to the member doing the work:**
- explaining existing code, errors and library APIs;
- suggesting test cases, edge cases or review points that the member then checks;
- drafting boilerplate or documentation text that the member edits and verifies;
- checking wording and grammar.

**Not allowed:**
- making architecture or contract decisions (ADRs are written and justified by the team);
- performing or replacing a cross-review: approvals come from the human partner only;
- committing, pushing, opening or merging PRs, or being listed as a co-author;
- receiving secrets, credentials or real personal data in prompts.

**Rules for using it:**
- Any AI-assisted code must be read, run and covered by tests before the PR is opened.
- If a PR contains a substantial AI-assisted part, the author says so briefly in the PR description, so the reviewer knows to look at it carefully.
- The reviewer may ask the author to explain any line. Not being able to explain it means the change is not ready.

Part I (up to `baseline-part1`) used a different, AI-centred workflow, documented in `Final_report.md`. That document is kept unchanged as a baseline artifact.

## 9. H1 candidate need

**Edit an existing task** (title, priority, due date) in the CLI and the Streamlit UI, with input validation.

Why this need fits:
- It is small, user-visible and builds on the existing domain (`TaskManager`, task models).
- It has clear success and failure states for H2, for example an invalid date, invalid priority or unknown task ID.
- It touches persistence, which is useful for H4 (state invariants, compatibility with previously saved `tasks.json`).

**Readiness gaps for H1:** no tests (D8), crashes on invalid input (D1), unstable IDs (D5, since editing addresses tasks by ID).
