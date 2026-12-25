#!/usr/bin/env python3
"""Regenerate synthetic review vectors and transport envelopes."""

from __future__ import annotations

from _cli import require_no_arguments
from violet_line.release_artifacts import build_release_artifacts


def main() -> int:
    require_no_arguments("gen_release_artifacts.py")
    print(build_release_artifacts())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
