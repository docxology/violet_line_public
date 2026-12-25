#!/usr/bin/env python3
"""Validate an installed Violet Line distribution in an isolated environment."""

from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.resources
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import violet_line
from violet_line import canonical_assessment, ledger_envelope, review_json
from violet_line.version import __version__

DISTRIBUTION_NAMES = ("violet_line", "violet-line")
REQUIRED_RESOURCES = ("py.typed", "affected-parties.json")
REVIEW_DAY = "2026-10-20"
SUBJECT = "synthetic-quotation-review"
_EXTRA_MARKER = re.compile(r"\bextra\s*==")


def prefix_issues(prefix: Path, package_file: Path) -> tuple[str, ...]:
    """Fail when the imported package resolves outside the active prefix."""

    try:
        package_file.resolve().relative_to(prefix.resolve())
    except (OSError, ValueError):
        return (f"package is outside sys.prefix: {package_file}",)
    return ()


def distribution_metadata_issues(
    installed_version: str | None,
    expected_version: str,
    requires: tuple[str, ...] | None,
    resources: frozenset[str],
) -> tuple[str, ...]:
    """Check installed version, runtime requirements, and package resources."""

    issues: list[str] = []
    if installed_version != expected_version:
        issues.append(
            f"installed version mismatch: {installed_version!r} != {expected_version!r}"
        )
    runtime = [
        requirement
        for requirement in (requires or ())
        if not _EXTRA_MARKER.search(requirement)
    ]
    if runtime:
        issues.append("unexpected runtime dependencies: " + ", ".join(runtime))
    for name in REQUIRED_RESOURCES:
        if name not in resources:
            issues.append("missing packaged resource: " + name)
    return tuple(issues)


def round_trip_issues(
    report: bytes,
    envelope: bytes,
    expected_report: bytes,
    expected_envelope: bytes,
) -> tuple[str, ...]:
    """Compare CLI bytes with native canonical output and the report reference."""

    issues: list[str] = []
    if report != expected_report:
        issues.append("report bytes differ from canonical assessment")
    if envelope != expected_envelope:
        issues.append("envelope bytes differ from canonical transport")
    try:
        payload = json.loads(envelope.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        issues.append("envelope output is not valid UTF-8 JSON")
        return tuple(issues)
    if not isinstance(payload, dict):
        issues.append("envelope output is not a JSON object")
        return tuple(issues)
    expected_ref = hashlib.sha256(report).hexdigest()
    if payload.get("report_ref") != expected_ref:
        issues.append("envelope report_ref does not match report SHA-256")
    return tuple(issues)


def _run(command: list[str]) -> subprocess.CompletedProcess[bytes] | None:
    try:
        return subprocess.run(
            command,
            check=False,
            capture_output=True,
            timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def _console_command() -> list[str]:
    for name in ("violet-line", "violet-line.exe"):
        candidate = Path(sys.executable).with_name(name)
        if candidate.is_file():
            return [str(candidate)]
    return [sys.executable, "-I", "-m", "violet_line"]


def _distribution_record() -> importlib.metadata.Distribution | None:
    for name in DISTRIBUTION_NAMES:
        try:
            return importlib.metadata.distribution(name)
        except importlib.metadata.PackageNotFoundError:
            continue
    return None


def _round_trip_issues(source: bytes) -> tuple[str, ...]:
    assessment = review_json(source, as_of=REVIEW_DAY)
    expected_report = canonical_assessment(assessment).encode("utf-8")
    expected_envelope = json.dumps(
        ledger_envelope(assessment, __version__, SUBJECT).canonical(),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    command = _console_command()

    version_run = _run([sys.executable, "-I", "-m", "violet_line", "--version"])
    issues: list[str] = []
    if (
        version_run is None
        or version_run.returncode != 0
        or version_run.stdout.decode("utf-8", errors="replace").strip() != __version__
    ):
        issues.append(
            "python -I -m violet_line --version does not match package version"
        )

    with tempfile.TemporaryDirectory() as directory:
        submission = Path(directory) / "submission.json"
        submission.write_bytes(source)
        report_run = _run([*command, "report", str(submission), "--as-of", REVIEW_DAY])
        envelope_run = _run(
            [
                *command,
                "envelope",
                str(submission),
                "--as-of",
                REVIEW_DAY,
                "--subject",
                SUBJECT,
            ]
        )
    if report_run is None or report_run.returncode != 0:
        issues.append("installed report command failed")
        return tuple(issues)
    if envelope_run is None or envelope_run.returncode != 0:
        issues.append("installed envelope command failed")
        return tuple(issues)
    issues.extend(
        round_trip_issues(
            report_run.stdout,
            envelope_run.stdout,
            expected_report,
            expected_envelope,
        )
    )
    return tuple(issues)


def distribution_issues() -> tuple[str, ...]:
    """Validate metadata, resources, prefix containment, and CLI round trip."""

    issues: list[str] = []
    package_file = Path(violet_line.__file__)
    issues.extend(prefix_issues(Path(sys.prefix), package_file))

    distribution = _distribution_record()
    installed_version: str | None = None
    requires: tuple[str, ...] | None = None
    if distribution is None:
        issues.append("distribution metadata unavailable: violet_line")
    else:
        installed_version = distribution.version
        requires = tuple(distribution.requires or ())

    package_root = importlib.resources.files("violet_line")
    resources = frozenset(
        name for name in REQUIRED_RESOURCES if package_root.joinpath(name).is_file()
    )
    issues.extend(
        distribution_metadata_issues(
            installed_version, __version__, requires, resources
        )
    )

    try:
        source = package_root.joinpath("affected-parties.json").read_bytes()
    except (OSError, FileNotFoundError):
        issues.append("packaged synthetic input unavailable")
    else:
        issues.extend(_round_trip_issues(source))
    return tuple(issues)


if __name__ == "__main__":
    from _cli import require_no_arguments

    require_no_arguments("check_distribution.py")
    issues = distribution_issues()
    if issues:
        raise SystemExit("\n".join(issues))
    print("PASS installed distribution metadata, resources, and canonical round trip")
