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
- [ ] UI flow for editing (#8): Jevgenijs

## H2: Usable Increment and Reproducible Environment

Goal: editing works in CLI and Streamlit according to ADR 001.

| Work | Owner |
|---|---|
| `TaskManager.edit_task` with validation and exceptions (contract C1–C11) | Aleksandrs |
| Tests for contract C1–C11 | Andris |
| CLI menu item and Streamlit edit form with success and failure messages | Jevgenijs |
| Reproducible setup (pinned dependencies, run instructions verified on a clean environment), CI running the tests | Sergejs, Andris |

## H3: Verified Early Release

Goal: test the H2 increment against requirement-derived expectations, check test sensitivity, publish release `v0.1.0` and record feedback.

Owners: Andris (tests), Sergejs (release and feedback collection). Details are planned after H2.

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
- D11: loading changes completed recurring tasks
