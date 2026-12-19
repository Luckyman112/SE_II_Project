"""Check a pull request before review (docs/retrospective/h6-improvement.md).

Catches mistakes that reached main in H3-H4: a PR opened against the wrong base
branch, and copied text with placeholders left in it.

    python scripts/check_pr.py --base main --body-file body.txt

Exit code 1 lists every problem.
"""
import argparse
import re
import sys

PLACEHOLDERS = [
    (r"#<[^>]*>", "a number placeholder such as #<n> or #<issue>"),
    (r"(?<!\w)__(?!\w)", "a blank to fill in (__)"),
    (r"\bTODO\b", "TODO"),
]
LINK = re.compile(r"\b(Closes|Fixes|Resolves|Part of) #\d+", re.IGNORECASE)


def problems(base: str, body: str) -> list[str]:
    found = []
    if base != "main":
        found.append(f"The PR targets '{base}'. Pull requests go into 'main' (see #45).")
    if not LINK.search(body):
        found.append("The description does not link an issue: add 'Closes #<number>' or 'Part of #<number>'.")
    for pattern, what in PLACEHOLDERS:
        if re.search(pattern, body):
            found.append(f"The description still contains {what}.")
    return found


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True)
    parser.add_argument("--body-file", required=True)
    args = parser.parse_args(argv)
    with open(args.body_file, encoding="utf-8") as f:
        body = f.read()
    found = problems(args.base, body)
    for p in found:
        print(f"::error::{p}")
    if not found:
        print("PR description and base branch look fine.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
