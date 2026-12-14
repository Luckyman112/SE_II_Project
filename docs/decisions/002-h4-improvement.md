# ADR 002: Show Tasks with Their IDs Before Asking for an ID

- **Status:** Proposed on 2026-12-14. Accepted when the PR with this ADR is merged.
- **Decided by:** the team. Each member states their agreement in the PR.
- **Issues:** #31 (choice), #32 (implementation)

## Context

Three people tried the program (`docs/feedback/v0.1.0.md`). H4 implements **one** improvement that this feedback asks for.

In the CLI, "complete" (5), "delete" (6) and "edit" (10) ask for a task ID, but the IDs are only shown by item 4. The user has to leave, list the tasks, remember the number and come back.

The notes do not say which interface the testers used. We assume F1 and F4 are about the CLI, because Streamlit already shows the ID in every task title.

## Options

| Option | Feedback | Testers | Effort | Risk for existing data |
|---|---|---|---|---|
| **A. Show the tasks before asking for an ID** | F1, F4 | 2 of 3 | Small | None |
| B. One interface language | F3 | 1 | Medium, every message and many tests | None |
| C. Explain the priority scale | F5 | 1 | Small | None |
| D. Delete in Streamlit (D7) | F6 | 1 | Small | None |
| E. Save the description (D4) | F7 | 1 | Small | New optional field in the file |
| F. Better look | F2 | 1 | Unclear, no concrete request | None |

## Decision

Option A. It is the only point raised by more than one tester, and it also affects the new edit feature.

## Why not the others

They were raised once each. C, D and E are good next candidates and stay in the backlog. F needs a concrete request first.

## Behaviour contract

| # | Given | When | Then |
|---|---|---|---|
| E1 | Open and completed tasks | The user picks "delete" (6) | All tasks are listed with their IDs, then the ID is asked |
| E2 | Open and completed tasks | The user picks "complete" (5) or "edit" (10) | Only open tasks are listed, then the ID is asked |
| E3 | No task to choose from | The user picks 5, 6 or 10 | A message says so, no ID is asked, back to the menu |
| E4 | Any | The list is shown | It uses the current sort order and changes no data |

## Consequences

- **Data format:** unchanged. Files from Part I and v0.1.0 still load, and v0.1.0 can read files written by the new version.
- **Streamlit:** unchanged. Every task there already has its own buttons, and its ID is in the task title.
- **Tests:** E1–E4 in `tests/test_cli_task_choice.py`.
