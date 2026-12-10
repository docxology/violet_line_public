#!/usr/bin/env python3
"""Run the structural invariant battery over the live registry."""

from __future__ import annotations

from _cli import require_no_arguments

from violet_line import CONSENT_RULES, all_invariants, registry_digest


def main() -> int:
    require_no_arguments("check_registry.py")
    checks = all_invariants(CONSENT_RULES)
    failed = [check for check in checks if not check.passed]
    for check in checks:
        print(f"{'PASS' if check.passed else 'FAIL'}  {check.name}: {check.detail}")
    print(f"registry_digest: {registry_digest(CONSENT_RULES)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
