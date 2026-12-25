"""Local publication consistency checks; these do not certify external admission."""

from __future__ import annotations

import ast
import json
import re
import tomllib
from pathlib import Path

from .figures.plates import FIGURE_PLATES
from .release_artifacts import ROOT, check_release_artifacts
from .version import __version__

_IMAGE_PATTERN = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
_FIGURE_LABEL_PATTERN = re.compile(r"\{#(fig:[A-Za-z0-9_-]+)")
_TEST_NAME_PATTERN = re.compile(r"`(test_[A-Za-z0-9_]+)`")
_DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$")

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
    except (OSError, ValueError):
        issues.append("unreadable .zenodo.json")
        metadata = {}
    if not isinstance(metadata, dict):
        issues.append("unreadable .zenodo.json")
        metadata = {}
    if metadata.get("version") != __version__:
        issues.append("version mismatch: .zenodo.json")

    config_path = root / "docs/manuscript/config.yaml"
    try:
        config_text = config_path.read_text(encoding="utf-8")
    except OSError:
        config_text = ""
    paper_lines = _section_lines(config_text, "paper")
    paper = _direct_scalars(paper_lines, 2)
    if paper.get("version") != __version__:
        issues.append("version mismatch: docs/manuscript/config.yaml")

    citation_path = root / "CITATION.cff"
    try:
        citation_text = citation_path.read_text(encoding="utf-8")
    except OSError:
        citation_text = ""
    top_versions = [
        _unquote(match.group(1))
        for match in re.finditer(r"^version:\s*([^\n]+)$", citation_text, re.M)
    ]
    if top_versions != [__version__]:
        issues.append("version mismatch: CITATION.cff")

    preferred_lines = _section_lines(citation_text, "preferred-citation")
    preferred = _direct_scalars(preferred_lines, 2)
    paper_date = paper.get("date")
    if preferred.get("version") != __version__:
        issues.append("version mismatch: CITATION.cff preferred-citation")
    if not paper_date:
        issues.append("missing manuscript paper.date")
    if preferred.get("date-released") != paper_date:
        issues.append("metadata mismatch: release date")
    manuscripts = tuple(sorted((root / "docs/manuscript").glob("[0-9]*.md")))
    if not manuscripts:
        issues.append("empty manuscript scan")
        return issues

    for path in manuscripts:
        if any(
            line.rstrip().endswith(":::") and line.strip() != ":::"
            for line in path.read_text(encoding="utf-8").splitlines()
        ):
            issues.append("inline formalism fence: " + path.name)
    mapping = root / "docs/claim_test_map.md"
    names, test_issues = _test_names(root)
    issues.extend(test_issues)
    declared = (
        set(_TEST_NAME_PATTERN.findall(mapping.read_text(encoding="utf-8")))
        if mapping.is_file()
        else set()
    )
    manuscript_dir = root / "docs/manuscript"
    manuscript_declared: set[str] = set()
    if manuscript_dir.is_dir():
        for path in sorted(manuscript_dir.glob("*.md")):
            manuscript_declared.update(
                _TEST_NAME_PATTERN.findall(path.read_text(encoding="utf-8"))
            )
    unresolved = (declared | manuscript_declared) - names
    if not declared or not names or unresolved:
        issues.append("empty or unresolved claim-to-test map")

    issues.extend(
        "stale synthetic vector: " + path for path in check_release_artifacts(root)
    )
    return tuple(issues)
