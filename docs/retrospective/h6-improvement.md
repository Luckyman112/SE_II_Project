# H6: One Evidence-Based Improvement

- **Issue:** #43
- **Recorded by:** Sergejs Kravecs (delivery)

## Evidence

Reviewing our own PR history from H1 to H5 showed process mistakes that a person missed and that reached GitHub. All of them can be checked in the repository.

| # | What happened | Where | Effect |
|---|---|---|---|
| E1 | A PR was opened with base and compare swapped and merged into an old branch | PR #45 (base `test/d8-baseline-tests`) | The tests for #17 did not reach `main`; reopened as #50 |
| E2 | A review comment was posted from a draft with the blank `__` not filled in | Review on PR #62 | The review does not say what was measured |
| E3 | Issue numbers were guessed and pointed to the wrong issue | PR #9 (`Closes #2`), PR #10, PR #11 | Wrong issues closed; fixed in PR #12 |
| E4 | Merge commits name a reviewer who did not approve | Merge commits of PR #50, #51, #53 | History does not show who really reviewed; corrected by comments |
| E5 | Template fields left empty | Feedback issues #58–#60 | Interface and tester background unknown (`docs/feedback/v0.1.0.md`) |
| E6 | Code merged before the decision it implements | PR #63 merged before PR #61 | Small; no harm this time |

E1–E3 and E5 have the same cause: **text is copied or a form is filled in, and nobody checks it before pressing the button.** Reviewers look at the code, not at the PR description or the base branch.

## The improvement

**An automatic check on every pull request** (`.github/workflows/pr-check.yml`, `scripts/check_pr.py`). It fails when:

- the PR does not target `main` (E1),
- the description does not link an issue with `Closes #…` or `Part of #…`,
- the description still contains a placeholder: `#<n>`, `#<issue>`, `__` or `TODO` (E2, E3, E5).

It runs for PRs against any branch, so a PR like #45 gets a red check.

## Why this one

- It covers the most incidents (E1, E2, E3, E5) with one small change.
- It does not depend on people remembering a rule, which is exactly what failed.
- It is cheap: about 40 lines and a test per real incident (`tests/test_check_pr.py`).

**Not covered:** E4 and E6 need a person. For E4 the merge text must copy the reviewer from the PR page ("Reviewers" box), and E6 needs the order written in the PR description. E2 is only partly covered: the check reads PR descriptions, not review comments.

## How we will know it works

After the next 5 pull requests, count how often the check failed and what it caught. Write the result here.

| PRs after the change | Check failures | Real mistakes caught | False alarms |
|---|---|---|---|
| | | | |
