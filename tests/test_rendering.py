"""Subprocess rendering adapter: environment requirement and path wiring."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from violet_line.rendering import render_manuscript

_ENGINE_MODULE = '''"""Minimal real engine exposing the Template RenderManager API."""
from __future__ import annotations

import json
import os
from pathlib import Path


class RenderingConfig:
    def __init__(self, **values):
        self.__dict__.update(values)


class RenderManager:
    def __init__(self, config):
        self.config = config

    def _record(self, method, sources, manuscript_dir, name):
        probe = Path(self.config.output_dir) / "rendering_probe.json"
        data = (
            json.loads(probe.read_text(encoding="utf-8"))
            if probe.exists()
            else {"calls": []}
        )
        data["calls"].append(
            {
                "method": method,
                "sources": [Path(source).name for source in sources],
                "manuscript_dir": str(manuscript_dir),
                "name": name,
                "cwd": str(Path.cwd()),
                "pythonpath": os.environ.get("PYTHONPATH", ""),
                "config": {
                    "manuscript_dir": self.config.manuscript_dir,
                    "figures_dir": self.config.figures_dir,
                    "output_dir": self.config.output_dir,
                    "pdf_dir": self.config.pdf_dir,
                    "web_dir": self.config.web_dir,
                },
            }
        )
        probe.write_text(
            json.dumps(data, indent=2, sort_keys=True) + "\\n", encoding="utf-8"
        )
        return f"{method}:{name}"

    def render_combined_pdf(self, sources, manuscript_dir, name):
        return self._record("pdf", sources, manuscript_dir, name)

    def render_combined_web(self, sources, manuscript_dir, name):
        return self._record("web", sources, manuscript_dir, name)
'''


def _engine(root: Path) -> Path:
    engine = root / "engine"
    package = engine / "infrastructure"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "rendering.py").write_text(_ENGINE_MODULE, encoding="utf-8")
    return engine


def _project(root: Path) -> Path:
    manuscript = root / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "00_abstract.md").write_text("# Abstract\n", encoding="utf-8")
    (manuscript / "01_introduction.md").write_text("# Introduction\n", encoding="utf-8")
    (manuscript / "README.md").write_text("# Not a section\n", encoding="utf-8")
    (root / "output" / "figures").mkdir(parents=True)
    return root


@pytest.mark.parametrize("missing", ["VIOLET_TEMPLATE_ROOT", "VIOLET_RENDER_PYTHON"])
def test_render_manuscript_requires_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    monkeypatch.setenv("VIOLET_TEMPLATE_ROOT", str(_engine(tmp_path)))
    monkeypatch.setenv("VIOLET_RENDER_PYTHON", sys.executable)
    monkeypatch.delenv(missing, raising=False)
    with pytest.raises(ValueError, match=missing):
        render_manuscript(root=_project(tmp_path / "project"))


def test_render_manuscript_invokes_engine_with_root_and_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine = _engine(tmp_path)
    project = _project(tmp_path / "project")
    monkeypatch.setenv("VIOLET_TEMPLATE_ROOT", str(engine))
    monkeypatch.setenv("VIOLET_RENDER_PYTHON", sys.executable)

    render_manuscript(root=project)

    probe_path = project / "output" / "rendering_probe.json"
    assert probe_path.is_file()
    calls = json.loads(probe_path.read_text(encoding="utf-8"))["calls"]
    resolved_project = project.resolve()
    resolved_engine = engine.resolve()
    manuscript_dir = str(resolved_project / "docs" / "manuscript")
    assert [call["method"] for call in calls] == ["pdf", "web"]
    for call in calls:
        assert call["cwd"] == str(resolved_engine)
        assert call["pythonpath"] == str(resolved_engine)
        assert call["name"] == "violet_line"
        assert call["sources"] == ["00_abstract.md", "01_introduction.md"]
        assert call["manuscript_dir"] == manuscript_dir
        assert call["config"] == {
            "manuscript_dir": manuscript_dir,
            "figures_dir": str(resolved_project / "output" / "figures"),
            "output_dir": str(resolved_project / "output"),
            "pdf_dir": str(resolved_project / "output" / "pdf"),
            "web_dir": str(resolved_project / "output" / "web"),
        }
