"""Standalone dependency metadata and prepared integration inputs."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_dependencies_are_none() -> None:
    import tomllib

    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["dependencies"] == []
    dev = " ".join(data["dependency-groups"]["dev"])
    for allowed in ("pytest", "ruff"):
        assert allowed in dev


def test_envelopes_and_binding_present() -> None:
    for name in (
        "data/envelopes/violet_line_worked.json",
        "data/envelopes/violet_line_same_subject.json",
        "data/binding_declaration.json",
    ):
        path = ROOT / name
        assert path.exists(), f"prepared integration input missing: {name}"
        json.loads(path.read_text(encoding="utf-8"))
