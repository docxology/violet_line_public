import hashlib
import json
import subprocess

import pytest

from violet_line.release_report import release_packet, write_release_packet


def _git(root):
    subprocess.run(["git", "init", "-q"], cwd=root, check=True, capture_output=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True, capture_output=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-q",
            "-m",
            "receipt fixtures",
        ],
        cwd=root,
        check=True,
        capture_output=True,
    )


def receipts(root, git=True):
    verification = root / "output/verification"
    verification.mkdir(parents=True)
    (verification / "junit.xml").write_text(
        '<testsuites><testsuite tests="2" failures="0" errors="0" skipped="0"/></testsuites>'
    )
    (verification / "coverage.json").write_text(
        json.dumps({"totals": {"percent_covered": 95.5}})
    )
    for name, body in (
        ("lint", "All checks passed!"),
        ("types", "0 errors, 0 warnings"),
        (
            "registry",
            "PASS  rules: ok\nPASS  tags: ok\nregistry_digest: " + "0" * 64 + "\n",
        ),
        ("publication", "PASS"),
        ("pdf-check", "No syntax or stream encoding errors"),
    ):
        (verification / f"{name}.log").write_text(body)
    reports = root / "output/reports"
    reports.mkdir(parents=True)
    (reports / "rendered_provenance.json").write_text(
        json.dumps(
            {
                "schema_version": "template-rendered-provenance-v2",
                "consumed_manuscript": ["docs/manuscript/00_abstract.md"],
            }
        )
    )
    (reports / "validation_report.json").write_text(
        json.dumps({"status": "PASS", "pages": 1})
    )
    for name in (
        "pdf/violet_line_combined.pdf",
        "web/index.html",
        "figures/figure_registry.json",
    ):
        path = root / "output" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"synthetic unit-test artifact")
    if git:
        _git(root)
    return verification


def test_packet_derives_counts_and_artifact_hashes(tmp_path):
    receipts(tmp_path)
    result = release_packet(tmp_path)
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=tmp_path,
        check=True,
        text=True,
        capture_output=True,
    ).stdout.strip()
    assert head in result
    assert "2 passed" in result and "95.50%" in result
    assert hashlib.sha256(b"synthetic unit-test artifact").hexdigest() in result


def test_write_release_packet_uses_supplied_root(tmp_path):
    receipts(tmp_path)
    relative = write_release_packet(tmp_path)
    assert relative == "docs/releases/v0.6.0.md"
    content = (tmp_path / relative).read_text(encoding="utf-8")
    assert "2 passed" in content


def test_packet_rejects_missing_git_head(tmp_path):
    receipts(tmp_path, git=False)
    with pytest.raises(ValueError, match="git HEAD"):
        release_packet(tmp_path)


@pytest.mark.parametrize(
    "change",
    [
        "empty",
        "red",
        "skipped",
        "coverage",
        "lint",
        "registry_fail",
        "registry_unexpected",
        "registry_noise",
        "report_missing",
        "report_invalid",
        "report_empty",
    ],
)
def test_packet_rejects_missing_or_red_evidence(tmp_path, change):
    verification = receipts(tmp_path)
    reports = tmp_path / "output/reports"
    if change == "empty":
        (verification / "junit.xml").write_text("<testsuites/>")
    elif change == "red":
        (verification / "junit.xml").write_text(
            '<testsuites><testsuite tests="2" failures="1" errors="0" skipped="0"/></testsuites>'
        )
    elif change == "skipped":
        (verification / "junit.xml").write_text(
            '<testsuites><testsuite tests="2" failures="0" errors="0" skipped="1"/></testsuites>'
        )
    elif change == "coverage":
        (verification / "coverage.json").write_text('{"totals":{"percent_covered":40}}')
    elif change == "lint":
        (verification / "lint.log").write_text("failed")
    elif change == "registry_fail":
        (verification / "registry.log").write_text("PASS  rules: ok\nFAIL  tags: bad\n")
    elif change == "registry_unexpected":
        (verification / "registry.log").write_text(
            "PASS  rules: ok\nready for release\n"
        )
    elif change == "registry_noise":
        (verification / "registry.log").write_text("registry_digest: abc\n")
    elif change == "report_missing":
        (reports / "validation_report.json").unlink()
    elif change == "report_invalid":
        (reports / "rendered_provenance.json").write_text("{")
    else:
        (reports / "validation_report.json").write_text("{}")
    with pytest.raises(ValueError):
        release_packet(tmp_path)


def test_packet_accepts_registry_pass_and_digest_receipt(tmp_path):
    verification = receipts(tmp_path)
    assert (verification / "registry.log").read_text(encoding="utf-8").splitlines()[
        -1
    ] == "registry_digest: " + "0" * 64
    assert "2 passed" in release_packet(tmp_path)


def _template_validation_report():
    return {
        "checks": {"Artifact manifest": True, "PDF validation": True},
        "summary": {"all_passed": True, "failed": 0, "passed": 2, "total_checks": 2},
        "validated_inputs": {"schema_version": "template-validated-rendered-inputs-v1"},
    }


def _template_provenance():
    return {
        "consumed_manuscript": [{"source_path": "docs/manuscript/00_abstract.md"}],
        "schema_version": "template-rendered-provenance-v2",
    }


def test_packet_accepts_real_template_reports(tmp_path):
    receipts(tmp_path)
    reports = tmp_path / "output/reports"
    (reports / "validation_report.json").write_text(
        json.dumps(_template_validation_report())
    )
    (reports / "rendered_provenance.json").write_text(
        json.dumps(_template_provenance())
    )
    assert "2 passed" in release_packet(tmp_path)


def test_packet_accepts_minimal_passing_receipts(tmp_path):
    receipts(tmp_path)
    reports = tmp_path / "output/reports"
    (reports / "validation_report.json").write_text(
        json.dumps({"status": "PASS", "pages": 1})
    )
    (reports / "rendered_provenance.json").write_text(
        json.dumps(
            {
                "schema_version": "test-minimal-provenance",
                "consumed_manuscript": ["docs/manuscript/00_abstract.md"],
            }
        )
    )
    assert "2 passed" in release_packet(tmp_path)


@pytest.mark.parametrize(
    "change",
    [
        "template_not_passed",
        "template_failed_nonzero",
        "template_missing_failed",
        "template_failed_bool",
        "template_check_false",
        "template_check_not_bool",
        "template_checks_not_object",
        "template_missing_summary",
        "minimal_failed",
        "minimal_missing_status",
        "minimal_lowercase_status",
    ],
)
def test_packet_rejects_unpassed_validation_reports(tmp_path, change):
    receipts(tmp_path)
    path = tmp_path / "output/reports/validation_report.json"
    report = _template_validation_report()
    if change == "template_not_passed":
        report["summary"]["all_passed"] = False
    elif change == "template_failed_nonzero":
        report["summary"]["failed"] = 1
    elif change == "template_missing_failed":
        del report["summary"]["failed"]
    elif change == "template_failed_bool":
        report["summary"]["failed"] = False
    elif change == "template_check_false":
        report["checks"]["PDF validation"] = False
    elif change == "template_check_not_bool":
        report["checks"]["PDF validation"] = 1
    elif change == "template_checks_not_object":
        report["checks"] = ["PDF validation"]
    elif change == "template_missing_summary":
        del report["summary"]
    elif change == "minimal_failed":
        report = {"status": "FAIL", "pages": 1}
    elif change == "minimal_missing_status":
        report = {"pages": 1}
    else:
        report = {"status": "pass", "pages": 1}
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError):
        release_packet(tmp_path)


@pytest.mark.parametrize(
    "change",
    [
        "missing_schema",
        "blank_schema",
        "non_string_schema",
        "missing_consumed",
        "empty_consumed",
        "empty_consumed_object",
        "consumed_empty_entry",
        "consumed_blank_entry",
        "consumed_not_container",
        "consumed_string",
    ],
)
def test_packet_rejects_incomplete_rendered_provenance(tmp_path, change):
    receipts(tmp_path)
    path = tmp_path / "output/reports/rendered_provenance.json"
    report = _template_provenance()
    if change == "missing_schema":
        del report["schema_version"]
    elif change == "blank_schema":
        report["schema_version"] = "   "
    elif change == "non_string_schema":
        report["schema_version"] = 2
    elif change == "missing_consumed":
        del report["consumed_manuscript"]
    elif change == "empty_consumed":
        report["consumed_manuscript"] = []
    elif change == "empty_consumed_object":
        report["consumed_manuscript"] = {}
    elif change == "consumed_empty_entry":
        report["consumed_manuscript"] = [{}]
    elif change == "consumed_blank_entry":
        report["consumed_manuscript"] = ["   "]
    elif change == "consumed_not_container":
        report["consumed_manuscript"] = 3
    else:
        report["consumed_manuscript"] = "docs/manuscript/00_abstract.md"
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError):
        release_packet(tmp_path)


@pytest.mark.parametrize(
    "coverage", [float("nan"), float("inf"), -float("inf"), 101, -1, True, "95.5"]
)
def test_packet_rejects_nonfinite_or_invalid_percentages(tmp_path, coverage):
    verification = receipts(tmp_path)
    (verification / "coverage.json").write_text(
        json.dumps({"totals": {"percent_covered": coverage}})
    )
    with pytest.raises(ValueError):
        release_packet(tmp_path)
