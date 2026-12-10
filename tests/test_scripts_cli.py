"""Thin CLI scripts: real subprocess runs; unexpected argv is rejected."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def _run(
    script: str, *args: str, root: Path = ROOT
) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = os.pathsep.join(
        (str(root / "src"), str(root / "scripts"))
    )
    return subprocess.run(
        [sys.executable, str(root / "scripts" / script), *args],
        capture_output=True,
        text=True,
        cwd=root,
        env=environment,
    )


def _sandbox(tmp_path: Path) -> Path:
    for folder in ("src", "scripts", "docs"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    for name in ("pyproject.toml", "CITATION.cff", ".zenodo.json"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    (tmp_path / "data").mkdir()
    return tmp_path


def test_check_registry_subprocess() -> None:
    good = _run("check_registry.py")
    bad = _run("check_registry.py", "--nope")
    assert good.returncode == 0, good.stdout + good.stderr
    assert bad.returncode != 0
    assert bad.stdout == ""


def test_gen_formalism_ledger_subprocess(tmp_path: Path) -> None:
    root = _sandbox(tmp_path)
    ledger = root / "data" / "formalism_claim_ledger.json"
    bad = _run("gen_formalism_ledger.py", "extra", root=root)
    assert bad.returncode != 0
    assert not ledger.exists()
    good = _run("gen_formalism_ledger.py", root=root)
    assert good.returncode == 0, good.stdout + good.stderr
    retained = ledger.read_bytes()
    bad = _run("gen_formalism_ledger.py", "extra", root=root)
    assert bad.returncode != 0
    assert ledger.read_bytes() == retained
