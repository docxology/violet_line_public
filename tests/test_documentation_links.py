"""Documentation link, figure-embedding, and machine-path guards."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from violet_line.figures import FIGURE_PLATES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = frozenset(
    {
        "output",
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "*.egg-info",
    }
)
_ABSOLUTE_PREFIXES = tuple("/" + name + "/" for name in ("Users", "Volumes", "home"))
_LINK = re.compile(r"!?\[[^\]]*\]\((?P<target>[^)]+)\)")
_EMBED = re.compile(
    r"!\[(?P<alt>[^\]]*)\]\((?P<path>[^)]+)\)"
    r"\{#(?P<label>fig:[a-z0-9-]+)(?P<attrs>[^}]*)\}"
)
_FIG_LABEL = re.compile(r"(?:#|@)(fig:[a-z0-9-]+)")


def _skipped(path: Path) -> bool:
    relative = path.relative_to(PROJECT_ROOT)
    return any(
        part in SKIP_DIRS or part.endswith(".egg-info") for part in relative.parts
    )


def _markdown_files() -> tuple[Path, ...]:
    files = [
        path
        for path in sorted(PROJECT_ROOT.rglob("*.md"))
        if path.is_file() and not _skipped(path)
    ]
    assert files, "documentation scan found zero Markdown files"
    return tuple(files)


def _link_path(raw: str) -> str | None:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split(maxsplit=1)[0]
    if not target or target.startswith("#"):
        return None
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
        return None
    path_part = unquote(target.split("#", 1)[0])
    if not path_part:
        return None
    if "output" in Path(path_part).parts:
        return None
    return path_part


def test_relative_markdown_links_resolve() -> None:
    broken: list[str] = []
    for markdown in _markdown_files():
        content = markdown.read_text(encoding="utf-8")
        for match in _LINK.finditer(content):
            path_part = _link_path(match.group("target"))
            if path_part is None:
                continue
            resolved = (markdown.parent / path_part).resolve()
            if not resolved.is_file():
                broken.append(
                    f"{markdown.relative_to(PROJECT_ROOT)} -> {match.group('target')}"
                )
    assert not broken, "broken relative Markdown links: " + ", ".join(broken)


def test_figure_plates_are_embedded_in_manuscript() -> None:
    section_files = sorted((PROJECT_ROOT / "docs" / "manuscript").glob("[0-9]*.md"))
    assert section_files, "manuscript scan found zero section files"
    plates = {plate.label: plate for plate in FIGURE_PLATES}
    embeds: dict[str, tuple[str, str, str]] = {}
    referenced: set[str] = set()
    for path in section_files:
        content = path.read_text(encoding="utf-8")
        referenced.update(_FIG_LABEL.findall(content))
        for match in _EMBED.finditer(content):
            label = match.group("label")
            assert label not in embeds, f"duplicate figure embed: {label}"
            embeds[label] = (
                match.group("path"),
                match.group("alt"),
                match.group("attrs"),
            )
    assert referenced <= set(plates), (
        f"unknown figure labels: {referenced - set(plates)}"
    )
    required = {
        plate.label for plate in FIGURE_PLATES if plate.name != "violet_line_cover"
    }
    assert required <= set(embeds), f"missing figure embeds: {required - set(embeds)}"
    assert set(embeds) <= set(plates), (
        f"unknown figure labels: {set(embeds) - set(plates)}"
    )
    for label, (path, alt, attrs) in embeds.items():
        plate = plates[label]
        assert path == f"../../output/figures/{plate.name}.png", label
        assert alt == plate.alt, label
        assert "width=100%" in attrs, label


def test_manuscript_config_cover_alt_matches_plate() -> None:
    config = (PROJECT_ROOT / "docs" / "manuscript" / "config.yaml").read_text(
        encoding="utf-8"
    )
    match = re.search(r'^\s+alt: "([^"\n]+)"\s*$', config, re.M)
    assert match is not None
    cover = next(plate for plate in FIGURE_PLATES if plate.name == "violet_line_cover")
    assert match.group(1) == cover.alt


def test_no_machine_local_absolute_paths() -> None:
    offenders: list[str] = []
    for path in sorted(PROJECT_ROOT.rglob("*")):
        if not path.is_file() or _skipped(path):
            continue
        raw = path.read_bytes()
        if b"\x00" in raw:
            continue
        try:
            content = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(content.splitlines(), start=1):
            if any(prefix in line for prefix in _ABSOLUTE_PREFIXES):
                offenders.append(f"{path.relative_to(PROJECT_ROOT)}:{number}")
    assert not offenders, "machine-local absolute paths: " + ", ".join(offenders)
