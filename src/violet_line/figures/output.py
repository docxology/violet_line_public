"""Filesystem and rasterization adapter for deterministic figure builds."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

RSVG_CONVERT = "rsvg-convert"


def artifact_digest(path: Path) -> str:
    """Return the SHA-256 of one generated artifact's bytes."""

    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve_converter() -> Path:
    """Resolve ``rsvg-convert`` from PATH or fail with an actionable message."""

    converter = shutil_which()
    if converter is None:
        raise RuntimeError(
            "rsvg-convert is required to rasterize deterministic SVG figures; "
            "install librsvg so rsvg-convert is on PATH"
        )
    return Path(converter)


def shutil_which() -> str | None:
    """One-hop indirection over ``shutil.which`` for a documented env override."""

    override = os.environ.get("VIOLET_LINE_RSVG_CONVERT")
    if override:
        return override
    import shutil

    return shutil.which(RSVG_CONVERT)


def rasterize_svg(svg_path: Path, png_path: Path, converter: Path) -> None:
    """Rasterize one deterministic SVG through the pinned shared converter."""

    subprocess.run([str(converter), "-o", str(png_path), str(svg_path)], check=True)


def write_registry(figures_dir: Path, registry: dict[str, object]) -> Path:
    """Write the generated figure registry and return its path."""

    registry_path = figures_dir / "figure_registry.json"
    registry_path.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return registry_path
