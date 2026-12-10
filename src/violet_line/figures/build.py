"""Deterministic Violet Line figure builders and registry."""

from __future__ import annotations

from pathlib import Path

from violet_line import (
    CONSENT_RULES,
    RULE_TAG_VOCABULARY,
    __version__,
    registry_digest,
)
from violet_line.figures.output import (
    artifact_digest,
    rasterize_svg,
    resolve_converter,
    write_registry,
)
from violet_line.figures.plates import FIGURE_PLATES

ROOT = Path(__file__).resolve().parents[3]

FIGURE_REGISTRY_SCHEMA = "2.0"


def build_figures(project_root: Path | None = None) -> list[Path]:
    """Write every deterministic figure and the registry; return artifacts."""

    root = (project_root or ROOT).resolve()
    figures = root / "output" / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    converter = resolve_converter()
    produced: list[Path] = []
    entries: list[dict[str, str]] = []
    for plate in FIGURE_PLATES:
        svg_path = figures / f"{plate.name}.svg"
        png_path = figures / f"{plate.name}.png"
        svg_path.write_text(str(plate.render()), encoding="utf-8")
        rasterize_svg(svg_path, png_path, converter)
        produced.extend([svg_path, png_path])
        entries.append(
            {
                "label": plate.label,
                "filename": png_path.name,
                "caption": plate.caption,
                "alt_text": plate.alt,
                "interpretive_claim": plate.interpretive_claim,
                "epistemic_boundary": plate.epistemic_boundary,
                "source": "violet_line registry, intake, and verdict semantics",
                "generated_by": "violet_line.figures.build_figures",
                "format": "PNG rasterized from deterministic SVG",
                "source_digest": registry_digest(CONSENT_RULES),
                "png_digest": artifact_digest(png_path),
                "svg_digest": artifact_digest(svg_path),
            }
        )
    registry: dict[str, object] = {
        "schema_version": FIGURE_REGISTRY_SCHEMA,
        "package_version": __version__,
        "registry_digest": registry_digest(CONSENT_RULES),
        "rule_count": len(CONSENT_RULES),
        "tag_vocabulary": sorted(RULE_TAG_VOCABULARY),
        "figures": entries,
    }
    # The title-page pointer repeats the cover plate's registered contract so
    # the renderer's `paper.cover.image` key has something to be bound to.
    registry["cover"] = dict(entries[0])
    produced.append(write_registry(figures, registry))
    return produced


__all__ = [
    "FIGURE_PLATES",
    "FIGURE_REGISTRY_SCHEMA",
    "build_figures",
]
