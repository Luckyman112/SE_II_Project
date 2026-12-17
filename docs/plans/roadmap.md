# Project Roadmap (SE II)

The Part I roadmap is kept in the git history (tag `baseline-part1`).

Each milestone matches a course assignment and a GitHub milestone. Later milestones depend on the results of earlier ones (H4 builds on H3 feedback, H6 on the H5 release), so their details are planned when the previous milestone is done.

## H1: Architecture, Contract and Baseline

Need: edit an existing task (issue #2).

- [x] Onboarding: baseline, defects, roles, policies (PR #1)
- [x] README setup fixed, D9 (PR #3)
- [x] ADR 001 and behaviour contract for editing (#4, PR #9)
- [x] Stable task IDs, D5 (#6, PR #11)
- [x] Test harness and baseline tests, D8 (#5, PR #20)
- [x] UI flow for editing (#8, PR #46)

## H2: Usable Increment and Reproducible Environment

Goal: editing works in CLI and Streamlit according to ADR 001.

- [x] `TaskManager.edit_task` with validation and exceptions, contract C1–C11 (#16, PR #21): Aleksandrs
- [x] Tests for contract C1–C11 (#17): Andris
- [x] CLI menu item and Streamlit edit form (#18, PR #48): Jevgenijs
- [x] Pinned dependencies and CI running the tests (#19, PR #22): Sergejs, Andris
- [x] D11: loading keeps completed recurring tasks unchanged (#15, PR #47): Aleksandrs

## H3: Verified Early Release

Goal: test the H2 increment against requirement-derived expectations, check test sensitivity, publish release `v0.1.0` and record feedback.

- [x] Tests derived from requirements R1–R6 (#26): Andris
- [x] CLI tests for R7, R8 (#27): Jevgenijs
- [x] Test report: coverage gaps and test sensitivity (#28): Andris
- [ ] Release `v0.1.0` following the runbook (#29): Sergejs
- [ ] Feedback from at least two people who did not write the feature (#30): Sergejs

## H4: Feedback, State and Integration Assurance

- [x] Feedback summary and improvement chosen in ADR 002 (#30, #31, PR #61)
- [x] List tasks with their IDs before asking for an ID (#32, PR #63): Jevgenijs
- [x] Streamlit edit form tests, gap from the H3 report (#57, PR #62): Jevgenijs
- [x] State invariant tests (#33, PR #56): Andris
- [x] Compatibility with Part I and v0.1.0 files, end-to-end CLI test (#34, #35, PR #65): Aleksandrs

## H5: Operational Release and Recovery

- [x] Backup and restore script (#36, PR #52): Aleksandrs
- [x] Trust boundary: validate loaded files (#37, PR #64): Aleksandrs
- [ ] Release `v0.2.0` and acceptance against R1–R8 and ADR 002 (#38): Sergejs
- [ ] Rollback and data restoration drill in an isolated environment (#39): Jevgenijs

## H6: Maintenance, Handover and Retirement

- [ ] Small change after the H5 release (#40): Aleksandrs
- [ ] Regression check and handover document (#41): Sergejs
- [ ] Retire an old test target, keeping history and data (#42): Andris
- [ ] One evidence-based improvement (#43): Sergejs

## Candidate backlog (not scheduled)

- D1–D3: input and console crashes in the CLI
- D4: description lost on save
- D6, D7: Streamlit persistence, delete and date sort
- D10: replace committed `tasks.json` with a synthetic fixture
