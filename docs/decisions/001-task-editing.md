# ADR 001: Editing an existing task

- **Status:** Accepted
- **Date:** 2026-12-08
- **Owner:** Sergejs Kravecs (architecture)
- **Agreed by:** the team
- **Related:** issue #2 (feature), #4 (this ADR), #6 (stable IDs, done in PR #11), #8 (UI flow)

## Context

After a task is created, users cannot change it. The only state change available is `mark_completed()`. The H1 candidate need is to edit a task's title, priority and due date from both the CLI (`main.py`) and the Streamlit UI (`app.py`).

Relevant facts about the baseline (`baseline-part1`):
- `TaskManager` already owns operations addressed by task ID: `remove_task(task_id)` and `mark_task_completed(task_id)`. Both return `bool`.
- Task classes (`Task`, `DeadlineTask`, `RecurringTask`) have no setters.
- Input validation does not exist. Invalid input crashes the CLI (D1).
- Task IDs are not persisted and change after load (D5).
- The CLI accepts any integer priority. Streamlit maps Low/Medium/High to 3/2/1.

## Decision

1. **Entry point.** Add `TaskManager.edit_task(task_id, title=None, priority=None, due_date=None)`. Only the arguments that are passed change. CLI and Streamlit call only this method and never change task objects directly.
2. **Validation in the domain.** All rules below are checked inside the domain (`TaskManager` / task classes), so CLI and Streamlit share one set of rules.
3. **Errors as exceptions.** The method raises:
   - `TaskNotFoundError` if no task has the given ID;
   - `ValidationError` with a readable message if any rule is broken.
   The UI catches these and shows the message. On any error the task stays unchanged.
4. **Editable fields.**
   - Title and priority: all task types.
   - Due date: `DeadlineTask` only.
   - Interval and next run of `RecurringTask`: not editable in this decision.
   - Completed tasks: not editable.
5. **Validation rules.**
   - Title: not empty after trimming spaces.
   - Priority: integer ≥ 1, no upper limit.
   - Due date: a valid date and time. Past dates are allowed.
6. **Persistence.** Editing changes tasks in memory only. Saving stays manual (CLI menu option 8), as for all other operations.

## Behaviour contract

Every failure leaves the task exactly as it was.

| # | Input | Result |
|---|---|---|
| C1 | existing open task, new valid title | title changed |
| C2 | existing open task, new priority `3` | priority changed |
| C3 | existing open `DeadlineTask`, valid new due date (future or past) | due date changed |
| C4 | several valid fields at once | all of them changed |
| C5 | no fields passed | nothing changed, no error |
| C6 | unknown task ID | `TaskNotFoundError` |
| C7 | title empty or only spaces | `ValidationError` |
| C8 | priority `0`, negative or not an integer | `ValidationError` |
| C9 | due date given for a `SimpleTask` or `RecurringTask` | `ValidationError` |
| C10 | task is already completed | `ValidationError` |
| C11 | one valid and one invalid field | `ValidationError`, neither field changed |

## Alternatives considered

- **Setters on task objects, called by the UI directly.** Rejected. Validation would be repeated in `main.py` and `app.py`, and the two could drift apart. It would also break the existing pattern where ID-based operations go through `TaskManager`.
- **Validation in each UI.** Rejected for the same duplication reason. Domain validation also makes the state invariant easy to test (needed in H4).
- **Return `True`/`False`, like `remove_task`.** Rejected. A boolean cannot tell the user *why* an edit failed, and H2 requires distinct failure states for the client.
- **Result object (`ok` + message).** Rejected as more code than exceptions for the same information.
- **Upper limit on priority (for example 1–5).** Rejected. Existing saved tasks with higher priorities would become invalid, which breaks compatibility with earlier data (H4).
- **Forbid past due dates.** Rejected. Creation allows them today and overdue notifications already exist. Forbidding them would be new, unrequested behaviour.
- **Editing recurring interval / next run, and autosave.** Deferred. Both are outside the "one small need" scope of H1/H2.

## Consequences

- One place to implement and test the rules: `TaskManager.edit_task`.
- Two error styles live side by side: older methods return `bool`, `edit_task` raises exceptions. New ID-based operations should follow the exception style.
- In Streamlit, edits last only for the browser session until D6 (no persistence in the UI) is fixed.
- **Precondition:** editing by ID is only reliable once IDs are stable across save and load (D5, issue #6). Fixed in PR #11.
- Test cases follow directly from contract rows C1–C11 (testing role, issue #5). UI success and failure messages follow from C6–C11 (frontend role, issue #8).
