"""Small SVG primitives for deterministic Violet Line plates."""

from __future__ import annotations

PAPER = "#fbf8fd"
INK = "#241a33"
LINE = "#c9b8e8"
VIOLET = "#7c3aed"
MUTED = "#6b5b8a"
PANEL = "#f1e9fb"
OK = "#2e7d32"
WARN = "#b26a00"

#: Widest canvas any plate may open, in canvas units. Rendered point size
#: depends only on the ratio of a label's size to the canvas width, because
#: the manuscript embeds every plate at a fraction of the text width.
MAX_CANVAS_WIDTH = 1600

#: Smallest label, in canvas units, any plate may draw. On a 1600-unit
#: canvas embedded full-width in a 7.84-inch text block (8.5in paper minus
#: 0.33in left and right margins per manuscript geometry), one unit renders
#: at ~0.353 pt, so 18 units renders at ~6.35 pt — just above a 6 pt floor.
MIN_TEXT_SIZE = 18


def escape_text(value: str) -> str:
    """Escape text inserted between SVG tags."""

    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def open_canvas(width: int, height: int) -> str:
    """Return the SVG opening and background for one plate."""

    if width > MAX_CANVAS_WIDTH:
        raise ValueError(
            f"canvas width {width} exceeds the {MAX_CANVAS_WIDTH}-unit cap"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}">\n'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PAPER}"/>\n'
    )


def rect(
    x: int,
    y: int,
    w: int,
    h: int,
    fill: str = PANEL,
    stroke: str = LINE,
    width: int = 2,
    dash: str = "",
) -> str:
    """Return one rounded panel rectangle."""

    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{dashed}/>\n'
    )


def text(
    x: int,
    y: int,
    value: str,
    size: int,
    fill: str = INK,
    weight: str = "400",
    anchor: str = "start",
) -> str:
    """Return one SVG text element, refusing a size below the legibility floor.

    Raises:
        ValueError: If ``size`` is under ``MIN_TEXT_SIZE``. Failing here is
            the point: an illegible label is a defect in the accessibility
            contract the figures rely on.
    """

    if size < MIN_TEXT_SIZE:
        raise ValueError(
            f"figure text size {size} is below the {MIN_TEXT_SIZE}-unit "
            "legibility floor"
        )
    return (
        f'<text x="{x}" y="{y}" font-family="Helvetica, Arial, sans-serif" '
        f'font-size="{size}" fill="{fill}" font-weight="{weight}" '
        f'text-anchor="{anchor}">'
        f"{escape_text(value)}</text>\n"
    )


def line(
    x1: int, y1: int, x2: int, y2: int, stroke: str = LINE, width: int = 2
) -> str:
    """Return one straight connector."""

    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{stroke}" stroke-width="{width}"/>\n'
    )


def close_canvas() -> str:
    """Return the SVG closing tag."""

    return "</svg>\n"
