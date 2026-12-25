#!/usr/bin/env python3
"""Invoke the isolated external renderer for the configured manuscript."""

from __future__ import annotations

from _cli import require_no_arguments
from violet_line.rendering import render_manuscript


def main() -> int:
    require_no_arguments("render_manuscript.py")
    render_manuscript()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
