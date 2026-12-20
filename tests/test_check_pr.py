"""Tests for scripts/check_pr.py. Every bad example is taken from a real PR in this repository."""
import pytest

from scripts.check_pr import main, problems

GOOD = "Adds tests.\n\nCloses #33\n\nHow verified: python -m pytest, 103 passed."


def test_good_pr_passes():
    assert problems("main", GOOD) == []


@pytest.mark.parametrize("body", ["Closes #17", "closes #17", "Part of #29", "Fixes #2"])
def test_issue_link_forms(body):
    assert problems("main", body) == []


def test_wrong_base_branch_like_pr_45():
    assert any("test/d8-baseline-tests" in p for p in problems("test/d8-baseline-tests", GOOD))


@pytest.mark.parametrize("body", [
    "Closes #<issue>",                       # copied before the issue existed
    "Merge PR #<n>: Add tests\n\nCloses #3",
    "Ran the mutation check: __ of 15 caught. Closes #57",  # as in the review of PR #62
    "Version: TODO\n\nCloses #58",           # unfilled template field
])
def test_placeholders_are_found(body):
    assert problems("main", body)


def test_missing_issue_link():
    assert any("link an issue" in p for p in problems("main", "Adds tests."))


def test_words_with_underscores_are_not_placeholders():
    assert problems("main", "Renames __init__ and test_c1__x. Closes #1") == []


def test_command_line(tmp_path, capsys):
    body = tmp_path / "body.txt"
    body.write_text("Closes #<n>", encoding="utf-8")
    assert main(["--base", "main", "--body-file", str(body)]) == 1
    assert "::error::" in capsys.readouterr().out
    body.write_text(GOOD, encoding="utf-8")
    assert main(["--base", "main", "--body-file", str(body)]) == 0
