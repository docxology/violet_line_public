"""Installed-distribution checks: argument guard and pure validation helpers."""

from __future__ import annotations

import hashlib
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _script_module():
    source = ROOT / "scripts" / "check_distribution.py"
    spec = importlib.util.spec_from_file_location("violet_check_distribution", source)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_distribution_script_rejects_arguments(tmp_path):
    source = ROOT / "scripts" / "check_distribution.py"
    result = subprocess.run(
        [sys.executable, str(source), "--unexpected"],
        capture_output=True,
        text=True,
        cwd=tmp_path,
    )
    assert result.returncode != 0
    assert result.stdout == ""


def test_prefix_containment_requires_package_inside_prefix(tmp_path):
    module = _script_module()
    prefix = tmp_path / "environment"
    prefix.mkdir()
    inside = prefix / "site-packages" / "violet_line" / "__init__.py"
    outside = tmp_path / "checkout" / "violet_line" / "__init__.py"
    assert module.prefix_issues(prefix, inside) == ()
    assert module.prefix_issues(prefix, outside)


def test_metadata_validation_rejects_bad_installed_state():
    module = _script_module()
    resources = frozenset({"py.typed", "affected-parties.json"})
    assert module.distribution_metadata_issues("0.6.0", "0.6.0", (), resources) == ()
    assert (
        module.distribution_metadata_issues(
            "0.6.0",
            "0.6.0",
            ("pytest; extra == 'dev'",),
            resources,
        )
        == ()
    )
    issues = module.distribution_metadata_issues(
        "0.5.0", "0.6.0", ("requests",), frozenset({"py.typed"})
    )
    assert any("installed version mismatch" in issue for issue in issues)
    assert any("unexpected runtime dependencies" in issue for issue in issues)
    assert any("missing packaged resource" in issue for issue in issues)


def test_round_trip_validation_compares_exact_bytes_and_reference():
    module = _script_module()
    report = b'{"status":"ACCOUNTED"}'
    reference = hashlib.sha256(report).hexdigest()
    envelope = ('{"report_ref":"' + reference + '"}').encode("utf-8")
    assert module.round_trip_issues(report, envelope, report, envelope) == ()
    issues = module.round_trip_issues(
        report,
        ('{"report_ref":"wrong"}').encode("utf-8"),
        b'{"status":"UNACCOUNTED"}',
        b"{}",
    )
    assert any("report bytes differ" in issue for issue in issues)
    assert any("envelope bytes differ" in issue for issue in issues)
    assert any("report_ref" in issue for issue in issues)


def test_distribution_script_uses_prefix_contract(tmp_path):
    import violet_line

    package_file = Path(violet_line.__file__).resolve()
    source = ROOT / "scripts" / "check_distribution.py"
    if package_file.is_relative_to(Path(sys.prefix).resolve()):
        result = subprocess.run(
            [sys.executable, str(source)],
            capture_output=True,
            text=True,
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert "PASS installed distribution" in result.stdout
    else:
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(ROOT / "src")
        result = subprocess.run(
            [sys.executable, str(source)],
            capture_output=True,
            text=True,
            cwd=tmp_path,
            env=environment,
        )
        assert result.returncode != 0
        assert "package is outside sys.prefix" in result.stderr
