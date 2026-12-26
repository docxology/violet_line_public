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


def test_standard_manuscript_validate_render_and_check(tmp_path: Path) -> None:
    good = _run("standard_manuscript.py", "--root", str(ROOT), "--validate-only")
    assert good.returncode == 0, good.stdout + good.stderr
    assert "[PASS] manuscript.placeholders" in good.stdout

    root = _sandbox(tmp_path)
    rendered = _run(
        "standard_manuscript.py", "--root", str(root), "--formats", "md,html", root=root
    )
    assert rendered.returncode == 0, rendered.stdout + rendered.stderr
    assert (root / "output/manuscript/render_manifest.json").is_file()
    checked = _run("standard_manuscript.py", "--root", str(root), "--check", root=root)
    assert checked.returncode == 0, checked.stdout + checked.stderr

    section = root / "docs/manuscript/00_abstract.md"
    section.write_text(
        section.read_text(encoding="utf-8") + "\nchanged\n", encoding="utf-8"
    )
    stale = _run("standard_manuscript.py", "--root", str(root), "--check", root=root)
    assert stale.returncode != 0
    assert "[FAIL] manuscript.render.sources: 00_abstract.md" in stale.stdout


def test_check_versioning_resolves_reexport_and_manuscript_version(
    tmp_path: Path,
) -> None:
    root = _sandbox(tmp_path)
    shutil.copyfile(ROOT / "CHANGELOG.md", root / "CHANGELOG.md")
    good = _run("check_versioning.py", "--root", str(root), root=root)
    assert good.returncode == 0, good.stdout + good.stderr
    assert "[PASS] versioning.package" in good.stdout
    assert "[PASS] versioning.manuscript" in good.stdout

    version_file = root / "src/violet_line/version.py"
    original_version = version_file.read_text(encoding="utf-8")
    version_file.write_text(
        original_version.replace('__version__ = "0.6.0"', '__version__ = "0.6.1"', 1),
        encoding="utf-8",
    )
    bad_package = _run("check_versioning.py", "--root", str(root), root=root)
    assert bad_package.returncode != 0
    assert "[FAIL] versioning.package" in bad_package.stdout
    version_file.write_text(original_version, encoding="utf-8")

    config = root / "docs/manuscript/config.yaml"
    original_config = config.read_text(encoding="utf-8")
    config.write_text(
        original_config.replace('version: "0.6.0"', 'version: "0.6.1"', 1),
        encoding="utf-8",
    )
    bad_manuscript = _run("check_versioning.py", "--root", str(root), root=root)
    assert bad_manuscript.returncode != 0
    assert "[FAIL] versioning.manuscript" in bad_manuscript.stdout
    config.write_text(original_config, encoding="utf-8")

    version_file.unlink()
    missing = _run("check_versioning.py", "--root", str(root), root=root)
    assert missing.returncode != 0
    assert "[FAIL] versioning.package" in missing.stdout
