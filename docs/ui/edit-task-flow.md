# UI flow: editing a task

- **Owner:** Jevgenijs Pitkevičs (frontend/client)
- **Related:** issue #8 (this flow), #2 (feature), ADR 001 (`docs/decisions/001-task-editing.md`)

This describes what the user sees when editing a task. Both interfaces call `TaskManager.edit_task(...)` and show its result. They do not validate input themselves (ADR 001, decision 2).

## CLI (`main.py`)

New menu item at the end, so existing numbers stay the same:

```
10) Edit task
```

Flow:

1. `Task ID: ` → user enters an ID.
2. For each editable field the current value is shown. Pressing Enter keeps it:
   ```
   Title [Buy milk]:
   Priority (1 = highest) [2]:
   Due date (YYYY-MM-DD HH:MM) [2026-12-20 18:00]:   ← deadline tasks only
   ```
3. Result:
   - success: `Task #3 updated.`
   - error: the message from the table below. The task is not changed, and the user returns to the menu.

If nothing was changed (all Enter), nothing happens and no error is shown (contract C5).

## Streamlit (`app.py`)

- Each **open** task card gets an **Edit** button next to **Done**. Completed tasks have no Edit button, just as they have no Done button now.
- **Edit** opens a form pre-filled with the current values: title, priority (Low / Medium / High) and, for deadline tasks only, due date and time.
- **Save** calls `edit_task`:
  - success: `st.success("Task updated.")`, and the list refreshes;
  - error: `st.error(<message>)`, the form stays open with the user's input.
- **Cancel** closes the form without changes.

## Messages

| Case (ADR 001) | Message |
|---|---|
| Success | `Task #<id> updated.` (CLI) / `Task updated.` (Streamlit) |
| C6 unknown ID | `Task #<id> not found.` |
| C7 empty title | `Title cannot be empty.` |
| C8 invalid priority | `Priority must be a whole number of 1 or more.` |
| C9 due date on a non-deadline task | `Only deadline tasks have a due date.` |
| C10 completed task | `Completed tasks cannot be edited.` |
| Wrong date format (CLI input) | `Use the format YYYY-MM-DD HH:MM.` |

## Notes

- In the CLI the ID and date are typed as text. If they cannot be parsed, the CLI shows the message above instead of crashing (unlike D1 today).
- In Streamlit, edits last only for the browser session until D6 is fixed.
