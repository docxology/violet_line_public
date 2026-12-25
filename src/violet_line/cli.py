"""Installed entry point for bounded native review and envelope export."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .envelope import ledger_envelope
from .serialization import canonical_assessment
from .submission import review_file
from .version import __version__


def main(argv: list[str] | None = None) -> int:
    """Write the selected canonical UTF-8 artifact to standard output."""
    parser = argparse.ArgumentParser(
        description="Review affected-party consent records at a declared date."
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report", help="write a restricted native assessment")
    envelope = commands.add_parser(
        "envelope", help="write a disclosure-reviewable transport envelope"
    )
    for command in (report, envelope):
        command.add_argument(
            "submission", type=Path, help="path to a UTF-8 JSON submission"
        )
        command.add_argument("--as-of", required=True, help="review day (YYYY-MM-DD)")
    envelope.add_argument(
        "--subject", required=True, help="reviewed subject identifier"
    )
    envelope.add_argument(
        "--source-ref",
        action="append",
        default=[],
        help="reviewed public source reference (repeatable)",
    )
    args = parser.parse_args(argv)

    try:
        assessment = review_file(args.submission, as_of=args.as_of)
        if args.command == "report":
            artifact = canonical_assessment(assessment)
        else:
            transport = ledger_envelope(
                assessment, __version__, args.subject, args.source_ref
            )
            artifact = json.dumps(
                transport.canonical(),
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            )
    except ValueError as error:
        parser.error(str(error))

    sys.stdout.buffer.write(artifact.encode("utf-8"))
    return 0
