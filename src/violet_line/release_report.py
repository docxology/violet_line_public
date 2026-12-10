"""Derive release notes from fresh local receipts; missing/red evidence blocks output."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import subprocess
import platform
import xml.etree.ElementTree as ET

from .release_artifacts import ROOT
from .version import __version__


def release_packet(root: Path = ROOT) -> str:
    verification = root / "output/verification"
    suites = ET.parse(verification / "junit.xml").getroot().findall("testsuite")
    if not suites or sum(int(s.attrib["tests"]) for s in suites) == 0:
        raise ValueError("empty test receipt")
    if any(int(s.attrib[k]) for s in suites for k in ("failures", "errors", "skipped")):
        raise ValueError("non-green test receipt")
    coverage = json.loads((verification / "coverage.json").read_text())["totals"][
        "percent_covered"
    ]
    if (
        type(coverage) not in (int, float)
        or not 0 <= coverage <= 100
        or not math.isfinite(coverage)
    ):
        raise ValueError("coverage must be a finite numeric percentage within bounds")
    if coverage < 90:
        raise ValueError("coverage below release floor")
    for name, success in (
        ("lint", "All checks passed!"),
        ("types", "0 errors, 0 warnings"),
        ("registry", "PASS"),
        ("publication", "PASS"),
        ("pdf-check", "No syntax or stream encoding errors"),
    ):
        if success not in (verification / f"{name}.log").read_text():
            raise ValueError("missing successful gate receipt: " + name)
    tests = sum(int(s.attrib["tests"]) for s in suites)
    implementation = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    ).stdout.strip()
    hashes = []
    for relative in (
        "output/pdf/violet_line_combined.pdf",
        "output/web/index.html",
        "output/figures/figure_registry.json",
    ):
        hashes.append(
            f"| `{relative}` | `{hashlib.sha256((root / relative).read_bytes()).hexdigest()}` |"
        )
    return f"""# v{__version__} qualification

Source commit: `{implementation}`

- Runtime: CPython {platform.python_version()}.
- Native tests: {tests} passed. No failures, errors, or skips.
- Branch-inclusive source coverage: {coverage:.2f}%.
- Ruff, type, registry, publication consistency, and PDF structure receipts: passed.

| Artifact | SHA-256 |
|---|---|
{chr(10).join(hashes)}

The retained gate logs establish these local results. Record renderer provenance,
distribution and hosted gates, independent review, and authenticated publication
identities in the release ledger for the selected candidate.
"""


def write_release_packet() -> str:
    path = ROOT / "docs/releases" / f"v{__version__}.md"
    path.write_text(release_packet(), encoding="utf-8")
    return str(path.relative_to(ROOT))
