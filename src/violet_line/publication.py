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


def _unquote(value: str) -> str:
    text = value.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    return text


def _leading_spaces(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _section_lines(text: str, header: str) -> tuple[str, ...]:
    """Return the indented block under a column-zero YAML-style key."""

    collected: list[str] = []
    inside = False
    for line in text.splitlines():
        if not inside:
            if line.rstrip() == f"{header}:":
                inside = True
            continue
        if line.strip() and not line.startswith((" ", "\t")):
            if not line.lstrip().startswith("#"):
                break
        collected.append(line)
    return tuple(collected)


def _direct_scalars(lines: tuple[str, ...], indent: int) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if _leading_spaces(line) != indent:
            continue
        stripped = line.strip()
        if stripped.startswith("-") or ":" not in stripped:
            continue
        key, _, raw = stripped.partition(":")
        value = _unquote(raw)
        if value:
            values[key.strip()] = value
    return values


def _nested_scalar(section_lines: tuple[str, ...], parent: str, key: str) -> str | None:
    for index, line in enumerate(section_lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped != f"{parent}:":
            continue
        parent_indent = _leading_spaces(line)
        for child in section_lines[index + 1 :]:
            child_stripped = child.strip()
            if not child_stripped or child_stripped.startswith("#"):
                continue
            if _leading_spaces(child) <= parent_indent:
                break
            if child_stripped.startswith(f"{key}:"):
                return _unquote(child_stripped.partition(":")[2])
        return None
    return None


def _source_version(root: Path) -> str | None:
    path = root / "src/violet_line/version.py"
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return None
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if not any(
            isinstance(target, ast.Name) and target.id == "__version__"
            for target in node.targets
        ):
            continue
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return node.value.value
    return None


def _test_names(root: Path) -> tuple[set[str], list[str]]:
    names: set[str] = set()
    issues: list[str] = []
    test_dir = root / "tests"
    for path in sorted(test_dir.glob("test_*.py")) if test_dir.is_dir() else ():
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            issues.append("unreadable test module: " + path.name)
            continue
        names.update(
            node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
        )
    return names, issues


def _version_issues(root: Path) -> list[str]:
    issues: list[str] = []
    source_version = _source_version(root)
    if source_version != __version__:
        issues.append("version mismatch: src/violet_line/version.py")

    try:
        project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        issues.append("unreadable pyproject.toml")
    else:
        if project.get("project", {}).get("version") != __version__:
            issues.append("version mismatch: pyproject.toml")

    try:
        lock = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        issues.append("unreadable uv.lock")
    else:
        packages = lock.get("package", [])
        locked = [
            package.get("version")
            for package in packages
            if isinstance(package, dict) and package.get("name") == "violet-line"
        ]
        if locked != [__version__]:
            issues.append("version mismatch: uv.lock")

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
    top_dates = [
        _unquote(match.group(1))
        for match in re.finditer(r"^date-released:\s*([^\n]+)$", citation_text, re.M)
    ]
    if top_dates and top_dates != [paper_date]:
        issues.append("metadata mismatch: release date")
    if paper_date and metadata.get("publication_date") != paper_date:
        issues.append("metadata mismatch: .zenodo.json publication_date")

    preferred_doi = preferred.get("doi")
    if preferred_doi:
        reference_text = "\n".join(_section_lines(citation_text, "references"))
        reference_dois = {
            _unquote(match.group(1))
            for match in re.finditer(r"^\s+doi:\s*([^\n]+)$", reference_text, re.M)
        }
        if not _DOI_PATTERN.match(preferred_doi):
            issues.append("invalid preferred-citation DOI")
        if preferred_doi in reference_dois:
            issues.append("preferred-citation DOI duplicates a historical reference")
    return issues


def _manuscript_issues(root: Path) -> list[str]:
    issues: list[str] = []
    manuscript_dir = root / "docs/manuscript"
    manuscripts = (
        tuple(sorted(manuscript_dir.glob("[0-9]*.md")))
        if manuscript_dir.is_dir()
        else ()
    )
    if not manuscripts:
        issues.append("empty manuscript scan")
        return issues

    for path in manuscripts:
        if any(
            line.rstrip().endswith(":::") and line.strip() != ":::"
            for line in path.read_text(encoding="utf-8").splitlines()
        ):
            issues.append("inline formalism fence: " + path.name)

    markdown_paths = (
        tuple(sorted(manuscript_dir.glob("*.md"))) if manuscript_dir.is_dir() else ()
    )
    known_labels = {plate.label for plate in FIGURE_PLATES}
    embedded: dict[str, set[Path]] = {}
    for path in markdown_paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            labels = _FIGURE_LABEL_PATTERN.findall(line)
            images = _IMAGE_PATTERN.findall(line)
            for label in labels:
                if label not in known_labels:
                    issues.append(
                        f"unknown manuscript figure label: {label} in {path.name}"
                    )
                for raw_image in images:
                    resolved = (path.parent / raw_image).resolve()
                    embedded.setdefault(label, set()).add(resolved)
    for plate in FIGURE_PLATES[1:]:
        expected = (root / "output/figures" / f"{plate.name}.png").resolve()
        if expected not in embedded.get(plate.label, set()):
            issues.append(
                "missing figure embedding: "
                f"{plate.label} -> output/figures/{plate.name}.png"
            )

    config_path = manuscript_dir / "config.yaml"
    try:
        config_text = config_path.read_text(encoding="utf-8")
    except OSError:
        config_text = ""
    cover_image = _nested_scalar(_section_lines(config_text, "paper"), "cover", "image")
    cover_plate = FIGURE_PLATES[0]
    if not cover_image:
        issues.append("metadata mismatch: cover image")
    else:
        cover_path = (config_path.parent / cover_image).resolve()
        expected_cover = (root / "output/figures" / f"{cover_plate.name}.png").resolve()
        if cover_path != expected_cover:
            issues.append("metadata mismatch: cover image")
    return issues


def publication_issues(root: Path = ROOT) -> tuple[str, ...]:
    issues = _version_issues(root)
    issues.extend(_manuscript_issues(root))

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
