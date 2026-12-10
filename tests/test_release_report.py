import json

import pytest

from violet_line.release_report import release_packet


def receipts(root):
    verification = root / "output/verification"
    verification.mkdir(parents=True)
    (verification / "junit.xml").write_text('<testsuites><testsuite tests="2" failures="0" errors="0" skipped="0"/></testsuites>')
    (verification / "coverage.json").write_text(json.dumps({"totals": {"percent_covered": 95.5}}))
    for name, body in (("lint", "All checks passed!"), ("types", "0 errors, 0 warnings"), ("registry", "PASS"), ("publication", "PASS"), ("pdf-check", "No syntax or stream encoding errors")):
        (verification / f"{name}.log").write_text(body)
    for name in ("pdf/violet_line_combined.pdf", "web/index.html", "figures/figure_registry.json"):
        path = root / "output" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"synthetic unit-test artifact")
    return verification


def test_packet_derives_counts_and_artifact_hashes(tmp_path):
    receipts(tmp_path)
    result = release_packet(tmp_path)
    assert "2 passed" in result and "95.50%" in result
    import hashlib
    assert hashlib.sha256(b"synthetic unit-test artifact").hexdigest() in result


@pytest.mark.parametrize("change", ["empty", "red", "coverage", "lint"])
def test_packet_rejects_missing_or_red_evidence(tmp_path, change):
    verification = receipts(tmp_path)
    if change == "empty":
        (verification / "junit.xml").write_text("<testsuites/>")
    elif change == "red":
        (verification / "junit.xml").write_text('<testsuites><testsuite tests="2" failures="1" errors="0" skipped="0"/></testsuites>')
    elif change == "coverage":
        (verification / "coverage.json").write_text('{"totals":{"percent_covered":40}}')
    else:
        (verification / "lint.log").write_text("failed")
    with pytest.raises(ValueError):
        release_packet(tmp_path)


@pytest.mark.parametrize("coverage", [float("nan"), float("inf"), -float("inf"), 101, -1, True, "95.5"])
def test_packet_rejects_nonfinite_or_invalid_percentages(tmp_path, coverage):
    verification = receipts(tmp_path)
    (verification / "coverage.json").write_text(json.dumps({"totals": {"percent_covered": coverage}}))
    with pytest.raises(ValueError):
        release_packet(tmp_path)
