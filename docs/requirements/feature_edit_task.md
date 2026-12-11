# Feature: Edit an Existing Task

- **Issue:** #2
- **Design:** ADR 001 (`docs/decisions/001-task-editing.md`), UI flow (`docs/ui/edit-task-flow.md`)

## User Story

**As a** user who made a mistake or whose plans changed,
**I want** to change a task's title, priority or due date after creating it,
**So that** my task list stays correct without deleting and re-creating tasks.

## Requirements

Each requirement has an ID so tests and the H3 test report can trace back to it.

| ID | Requirement | Contract rows |
|---|---|---|
| R1 | The user can change the title, priority and (for deadline tasks) the due date of an open task. | C1–C4 |
| R2 | Only the fields the user changes are changed. Leaving all fields as they are changes nothing. | C4, C5 |
| R3 | Invalid input is rejected with a message that says what is wrong. | C6–C9 |
| R4 | A rejected edit never changes the task, even partly. | C6–C11 |
| R5 | Completed tasks cannot be edited. | C10 |
| R6 | Edits are kept after saving and loading the task file. | — |
| R7 | The same rules apply in the CLI and the Streamlit UI. | — |
| R8 | A wrong input in the CLI never crashes the program. | — |

## Acceptance Criteria (BDD)

### Scenario 1: Change the title (R1)
- **Given** an open task #1 titled "Milk"
- **When** the user edits task #1 and enters the title "Bread"
- **Then** task #1 is titled "Bread" and the user sees "Task #1 updated."

### Scenario 2: Keep fields by pressing Enter (R2)
- **Given** an open task #1 with priority 2
- **When** the user edits task #1, presses Enter for every field
- **Then** task #1 still has its old title and priority 2

### Scenario 3: Change a deadline (R1)
- **Given** an open deadline task #2 due "2026-12-20 18:00"
- **When** the user enters "2027-01-15 09:00" as the due date
- **Then** task #2 is due "2027-01-15 09:00"

### Scenario 4: Invalid priority (R3, R4, R8)
- **Given** an open task #1 with priority 2
- **When** the user enters "0" or "abc" as the priority
- **Then** the user sees "Priority must be a whole number of 1 or more."
- **And** task #1 still has priority 2
- **And** the CLI returns to the menu without crashing

### Scenario 5: Unknown task (R3, R8)
- **Given** no task #99 exists
- **When** the user edits task #99
- **Then** the user sees "Task #99 not found."

### Scenario 6: Completed task (R5)
- **Given** task #1 is completed
- **When** the user tries to edit it
- **Then** the CLI shows "Completed tasks cannot be edited." and Streamlit shows no Edit button

### Scenario 7: Edit survives save and load (R6)
- **Given** the user changed the title of task #2 to "Edited"
- **When** the user saves the tasks and loads the file again
- **Then** task #2 is titled "Edited"

### Scenario 8: Same rules in both interfaces (R7)
- **Given** an open task
- **When** the user enters an empty title in the CLI or in the Streamlit form
- **Then** the CLI keeps the old title (Enter means "no change")
- **And** Streamlit shows "Title cannot be empty." and keeps the form open
- **And** in both cases the rule itself comes from `TaskManager.edit_task`

## Out of scope

- Editing the interval or next run of recurring tasks (ADR 001)
- Saving edits from the Streamlit UI to a file (D6)
