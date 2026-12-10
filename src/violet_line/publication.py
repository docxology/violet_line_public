"""Local publication consistency checks; these do not certify external admission."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

from .release_artifacts import ROOT, check_release_artifacts
from .version import __version__


def publication_issues(root: Path = ROOT) -> tuple[str, ...]:
    issues: list[str] = []
    for relative, pattern in (
        ("pyproject.toml", r'^version = "([^"\n]+)"'),
        ("CITATION.cff", r"^version: ([^\n]+)"),
        ("docs/manuscript/config.yaml", r'^  version: "([^"\n]+)"'),
    ):
        path = root / relative
        content = path.read_text(encoding="utf-8") if path.is_file() else ""
        matches = re.findall(pattern, content, re.M)
        if matches != [__version__]:
            issues.append("version mismatch: " + relative)
    try:
        metadata = json.loads((root / ".zenodo.json").read_text(encoding="utf-8"))
        if metadata.get("version") != __version__:
            issues.append("version mismatch: .zenodo.json")
    except (OSError, ValueError):
        issues.append("unreadable .zenodo.json")
    citation = root / "CITATION.cff"
    config = root / "docs/manuscript/config.yaml"
    cff = citation.read_text(encoding="utf-8") if citation.is_file() else ""
    yaml = config.read_text(encoding="utf-8") if config.is_file() else ""
    release_dates = re.findall(r'^date-released: "([^"\n]+)"', cff, re.M)
    manuscript_dates = re.findall(r'^  date: "([^"\n]+)"', yaml, re.M)
    if len(manuscript_dates) != 1 or (release_dates and release_dates != manuscript_dates):
        issues.append("metadata mismatch: release date")
    manuscripts = tuple(sorted((root / "docs/manuscript").glob("[0-9]*.md")))
    if not manuscripts:
        issues.append("empty manuscript scan")
    for path in manuscripts:
        if any(
            line.rstrip().endswith(":::") and line.strip() != ":::"
            for line in path.read_text(encoding="utf-8").splitlines()
        ):
            issues.append("inline formalism fence: " + path.name)
    mapping = root / "docs/claim_test_map.md"
    names = set()
    for path in sorted((root / "tests").glob("test_*.py")):
        names.update(
            node.name
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(node, ast.FunctionDef)
        )
    declared = (
        set(re.findall(r"`(test_[a-zA-Z0-9_]+)`", mapping.read_text(encoding="utf-8")))
        if mapping.is_file()
        else set()
    )
    if not declared or not names or declared - names:
        issues.append("empty or unresolved claim-to-test map")
    issues.extend(
        "stale synthetic vector: " + path for path in check_release_artifacts(root)
    )
    return tuple(issues)
