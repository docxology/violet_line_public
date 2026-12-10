"""Invoke an isolated external renderer; never modify or repair its engine."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess

from .release_artifacts import ROOT

_RENDER = '''
import sys
from pathlib import Path
from infrastructure.rendering import RenderManager, RenderingConfig
p = Path(sys.argv[1]).resolve()
m = p / "docs/manuscript"
c = RenderingConfig(manuscript_dir=str(m), figures_dir=str(p / "output/figures"),
    output_dir=str(p / "output"), pdf_dir=str(p / "output/pdf"), web_dir=str(p / "output/web"))
r = RenderManager(c)
sources = sorted(m.glob("[0-9]*.md"))
assert sources
print(r.render_combined_pdf(sources, m, "violet_line"))
print(r.render_combined_web(sources, m, "violet_line"))
'''


def render_manuscript() -> None:
    engine = os.environ.get("VIOLET_TEMPLATE_ROOT")
    interpreter = os.environ.get("VIOLET_RENDER_PYTHON")
    if not engine or not interpreter:
        raise ValueError("VIOLET_TEMPLATE_ROOT and VIOLET_RENDER_PYTHON must name an isolated engine and its external runtime")
    subprocess.run([interpreter, "-c", _RENDER, str(ROOT)], cwd=Path(engine), check=True,
                   env={**os.environ, "PYTHONPATH": str(Path(engine).resolve())})
