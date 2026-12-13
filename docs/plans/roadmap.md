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

Goal: one improvement chosen from H3 feedback, a verified state invariant, and compatibility with earlier `tasks.json` files.

Details are planned after the H3 feedback is in.

## H5: Operational Release and Recovery

Goal: operational release, acceptance and trust boundary, application rollback and data restoration in an isolated environment.

Owner: Sergejs (release and recovery), with the whole team for acceptance.

## H6: Maintenance, Handover and Retirement

Goal: one small change after H5, regression and handover check, retire an old test target while keeping history and data, one evidence-based improvement.

## Candidate backlog (not scheduled)

- D1–D3: input and console crashes in the CLI
- D4: description lost on save
- D6, D7: Streamlit persistence, delete and date sort
- D10: replace committed `tasks.json` with a synthetic fixture
