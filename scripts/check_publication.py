#!/usr/bin/env python3
"""Check publication metadata, manuscript fences, claim map and synthetic vectors."""

from __future__ import annotations

from _cli import require_no_arguments
from violet_line.publication import publication_issues


def main() -> int:
    require_no_arguments("check_publication.py")
    issues = publication_issues()
    if issues:
        raise SystemExit("\n".join(issues))
    print(
        "PASS publication metadata, manuscript fences, claim map and synthetic vectors"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
