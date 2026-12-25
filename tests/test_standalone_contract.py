"""Standalone dependency metadata and prepared integration inputs."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_dependencies_are_none() -> None:
    import re
    import tomllib

    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["dependencies"] == []
    requirements = data["dependency-groups"]["dev"]
    names = {
        re.split(r"[<>=!~]", requirement, maxsplit=1)[0].strip()
        for requirement in requirements
    }
    assert names == {"pytest", "pytest-cov", "ruff"}


def test_packaging_metadata() -> None:
    import tomllib

    from violet_line.version import (
        ASSESSMENT_SCHEMA,
        EVALUATOR_VERSION,
        __version__,
    )

    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = data["project"]
    assert project["version"] == __version__
    assert project["readme"] == "README.md"
    assert project["license"] == "Apache-2.0"
    assert project["license-files"] == [
        "LICENSE",
        "LICENSE-PROSE",
        "tests/fixtures/pinned_consumer/LICENSE",
    ]
    assert project["urls"]["Repository"] == (
        "https://github.com/docxology/violet_line_public"
    )
    setuptools = data["tool"]["setuptools"]
    assert setuptools["packages"]["find"]["where"] == ["src"]
    assert setuptools["package-data"]["violet_line"] == [
        "affected-parties.json",
        "py.typed",
    ]
    assert (ROOT / "src/violet_line/py.typed").is_file()
    assert (ROOT / "src/violet_line/__main__.py").is_file()
    assert (ROOT / "LICENSE-PROSE").is_file()
    assert (ROOT / "MANIFEST.in").is_file()
    assert ASSESSMENT_SCHEMA == "violet.assessment/3.0"
    assert EVALUATOR_VERSION == "violet.evaluator/3.0"


def test_envelopes_and_binding_present() -> None:
    for name in (
        "data/envelopes/violet_line_worked.json",
        "data/envelopes/violet_line_same_subject.json",
        "data/binding_declaration.json",
    ):
        path = ROOT / name
        assert path.exists(), f"prepared integration input missing: {name}"
        json.loads(path.read_text(encoding="utf-8"))
