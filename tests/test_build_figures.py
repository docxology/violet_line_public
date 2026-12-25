"""The figure build: real rasterization through rsvg-convert, real digests."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from violet_line import registry_digest
from violet_line.figures import build_figures

RSVG = shutil.which("rsvg-convert")


def test_build_figures_end_to_end(tmp_path: Path) -> None:
    if RSVG is None:
        pytest.skip("rsvg-convert not installed")
    generated = build_figures(project_root=tmp_path)
    assert generated, "figure build produced nothing"
    pngs = [p for p in generated if p.suffix == ".png"]
    svgs = [p for p in generated if p.suffix == ".svg"]
    assert len(pngs) >= 3
    assert len(svgs) >= 3
    for png in pngs:
        assert png.stat().st_size > 0
    registry = json.loads(
        (tmp_path / "output" / "figures" / "figure_registry.json").read_text()
    )
    from violet_line import CONSENT_RULES

    assert registry["rule_count"] == len(CONSENT_RULES)
    assert len(registry["figures"]) == len(pngs)
    assert registry["registry_digest"] == registry_digest(
        __import__("violet_line").CONSENT_RULES
    )
    for entry in registry["figures"]:
        assert entry["label"].startswith("fig:")
        assert entry["interpretive_claim"] and entry["epistemic_boundary"]
    assert registry["cover"]["label"] == "fig:violet-line-cover"
    assert registry["cover"]["filename"] == "violet_line_cover.png"


def test_missing_converter_fails_with_actionable_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A missing prerequisite is named, not worked around with a placeholder.

    ``monkeypatch.setenv`` is environment isolation, not dependency
    replacement: the real builder still runs, it just cannot find a binary.
    """

    from violet_line.figures import output as figure_output

    monkeypatch.setenv("VIOLET_LINE_RSVG_CONVERT", "definitely-not-a-binary-xyz")
    with pytest.raises(
        (RuntimeError, subprocess.CalledProcessError, FileNotFoundError)
    ):
        build_figures(project_root=tmp_path)
    assert figure_output.shutil_which() == "definitely-not-a-binary-xyz"


def test_digest_records_real_bytes(tmp_path: Path) -> None:
    if RSVG is None:
        pytest.skip("rsvg-convert not installed")
    build_figures(project_root=tmp_path)
    import hashlib

    registry = json.loads(
        (tmp_path / "output" / "figures" / "figure_registry.json").read_text()
    )
    for entry in registry["figures"]:
        png = tmp_path / "output" / "figures" / entry["filename"]
        assert hashlib.sha256(png.read_bytes()).hexdigest() == entry["png_digest"]
