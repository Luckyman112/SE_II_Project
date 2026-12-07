# Project Management Approach

## Framework: Kanban with pull requests

The team uses a lean, continuous-flow Kanban process. Work items are GitHub Issues. A member pulls an issue from the backlog, works on it in a separate branch and opens a pull request. The PR is merged into the protected `main` branch only after the assigned cross-review partner approves it.

Board columns: **Backlog → In progress → In review → Done**.

## Responsibility Matrix

Roles and cross-review partners are listed in [`ONBOARDING.md`](ONBOARDING.md) §5.

| Task Category | Primary Owner | Description / Rules |
| :--- | :--- | :--- |
| **Architecture & OOP Design** | Architecture role | Defines interfaces, abstract classes and design patterns. Records significant decisions as ADRs in `docs/decisions/`. |
| **Business Logic Implementation** | Backend/domain role | Implements models, storage and domain logic behind the agreed interfaces. |
| **Client / UI** | Frontend/client role | Implements the CLI and Streamlit interfaces, including success and failure states shown to the user. |
| **Testing** | Testing role | Writes requirement-derived and edge-case tests and maintains the CI checks. Authors add tests for their own changes. |
| **Code Review & Merge** | Cross-review partner | Every PR needs one approval from the author's cross-review partner. All conversations must be resolved before merge. |
| **Releases & Coordination** | Delivery coordination role | Plans milestones, tags releases and keeps the backlog and documentation current. |

## Definition of Done

- The linked issue's acceptance criteria are met.
- Tests are added or updated and pass locally.
- The PR is approved by the cross-review partner and merged with a merge commit.
- Docs are updated if behaviour changed.

## History

During Part I (up to tag `baseline-part1`) the project was developed solo with a hybrid human + AI workflow. That version of this document is kept in the git history.
