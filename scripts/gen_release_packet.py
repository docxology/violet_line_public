#!/usr/bin/env python3
"""Write the dated release packet from local review receipts."""

from __future__ import annotations

from _cli import require_no_arguments
from violet_line.release_report import write_release_packet


def main() -> int:
    require_no_arguments("gen_release_packet.py")
    print(write_release_packet())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
