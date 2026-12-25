"""Derive release notes from fresh local receipts; missing/red evidence blocks output."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import platform
import xml.etree.ElementTree as ET

from .release_artifacts import ROOT
from .version import __version__

_REGISTRY_DIGEST_LINE = re.compile(r"registry_digest: [0-9a-f]{64}")


def _required_text(verification: Path, name: str) -> str:
    path = verification / f"{name}.log"
    if not path.is_file():
        raise ValueError("missing gate receipt: " + name)
    return path.read_text(encoding="utf-8")


def _validation_report_issues(content: dict[str, object], name: str) -> None:
    if "summary" in content or "checks" in content:
        summary = content.get("summary")
        if not isinstance(summary, dict):
            raise ValueError("invalid validation summary: " + name)
        failed = summary.get("failed")
        if (
            summary.get("all_passed") is not True
            or type(failed) is not int
            or failed != 0
        ):
            raise ValueError("validation report did not pass: " + name)
        if "checks" in content:
            checks = content.get("checks")
            if not isinstance(checks, dict) or any(
                value is not True for value in checks.values()
            ):
                raise ValueError("validation report check failed: " + name)
        return
    failed = content.get("failed", 0)
    if (
        content.get("status") != "PASS"
        or type(failed) is not int
        or failed != 0
        or content.get("all_passed", True) is not True
    ):
        raise ValueError("validation receipt is not explicitly passing: " + name)


def _consumed_manuscript_ok(consumed: object) -> bool:
    if isinstance(consumed, list):
        return bool(consumed) and all(
            (isinstance(entry, str) and bool(entry.strip()))
            or (isinstance(entry, dict) and bool(entry))
            for entry in consumed
        )
    return isinstance(consumed, dict) and bool(consumed)


def _rendered_provenance_issues(content: dict[str, object], name: str) -> None:
    schema_version = content.get("schema_version")
    if not isinstance(schema_version, str) or not schema_version.strip():
        raise ValueError("missing rendered provenance schema version: " + name)
    if not _consumed_manuscript_ok(content.get("consumed_manuscript")):
        raise ValueError("missing consumed manuscript provenance: " + name)


def _report_issues(root: Path) -> None:
    for name in ("rendered_provenance.json", "validation_report.json"):
        path = root / "output/reports" / name
        if not path.is_file():
            raise ValueError("missing report: " + name)
        try:
            content = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise ValueError("invalid report: " + name) from error
        if not isinstance(content, dict):
            raise ValueError("invalid report: " + name)
        if not content:
            raise ValueError("empty report: " + name)
        if name == "validation_report.json":
            _validation_report_issues(content, name)
        else:
            _rendered_provenance_issues(content, name)


def release_packet(root: Path = ROOT) -> str:
    verification = root / "output/verification"
    try:
        junit = ET.parse(verification / "junit.xml").getroot()
    except (OSError, ET.ParseError) as error:
        raise ValueError("missing or invalid test receipt") from error
    suites = junit.findall("testsuite")
    try:
        tests = sum(int(s.attrib["tests"]) for s in suites)
        red = any(
            int(s.attrib[k]) for s in suites for k in ("failures", "errors", "skipped")
        )
    except (KeyError, ValueError) as error:
        raise ValueError("invalid test receipt") from error
    if not suites or tests == 0:
        raise ValueError("empty test receipt")
    if red:
        raise ValueError("non-green test receipt")
    try:
        coverage = json.loads(
            (verification / "coverage.json").read_text(encoding="utf-8")
        )["totals"]["percent_covered"]
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise ValueError("missing or invalid coverage receipt") from error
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
        ("publication", "PASS"),
        ("pdf-check", "No syntax or stream encoding errors"),
    ):
        if success not in _required_text(verification, name):
            raise ValueError("missing successful gate receipt: " + name)
    registry_lines = [
        line.strip()
        for line in _required_text(verification, "registry").splitlines()
        if line.strip()
    ]
    if not registry_lines or any(
        not (
            (line.startswith("PASS") and "FAIL" not in line)
            or _REGISTRY_DIGEST_LINE.fullmatch(line)
        )
        for line in registry_lines
    ):
        raise ValueError("missing successful gate receipt: registry")
    _report_issues(root)
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            check=False,
            text=True,
            capture_output=True,
        )
    except OSError as error:
        raise ValueError("git HEAD unavailable") from error
    implementation = completed.stdout.strip()
    if completed.returncode != 0 or not implementation:
        raise ValueError("git HEAD unavailable")
    hashes = []
    for relative in (
        "output/pdf/violet_line_combined.pdf",
        "output/web/index.html",
        "output/figures/figure_registry.json",
    ):
        path = root / relative
        if not path.is_file():
            raise ValueError("missing release artifact: " + relative)
        hashes.append(
            f"| `{relative}` | `{hashlib.sha256(path.read_bytes()).hexdigest()}` |"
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


def write_release_packet(root: Path = ROOT) -> str:
    path = root / "docs/releases" / f"v{__version__}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(release_packet(root), encoding="utf-8")
    return str(path.relative_to(root))
