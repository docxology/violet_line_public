from hashlib import sha256
from importlib.resources import files
import json

import pytest

from violet_line import __version__, canonical_assessment, review_file
from violet_line.cli import main
from violet_line.figures.plates import WORKED_REVIEW_DAY


def _valid_submission(tmp_path):
    source = tmp_path / "valid.json"
    source.write_text(
        json.dumps({"description": "p", "tags": ["research"], "records": []}),
        encoding="utf-8",
    )
    return source


def test_cli_report_reference_is_the_digest_of_the_exact_output(tmp_path, capsysbinary):
    source = tmp_path / "example.json"
    source.write_bytes(files("violet_line").joinpath("affected-parties.json").read_bytes())
    arguments = [str(source), "--as-of", WORKED_REVIEW_DAY]
    assert main(["report", *arguments]) == 0
    report = capsysbinary.readouterr().out
    assessment = review_file(source, as_of=WORKED_REVIEW_DAY)
    assert report == canonical_assessment(assessment).encode("utf-8")

    subject = "synthetic-quotation-é"
    public_ref = "https://example.org/synthetic-fixture"
    assert main(["envelope", *arguments, "--subject", subject, "--source-ref", public_ref]) == 0
    output = capsysbinary.readouterr().out
    envelope = json.loads(output)
    assert envelope["report_ref"] == sha256(report).hexdigest()
    assert envelope["schema_version"] == "line.report-envelope/1.0"
    assert envelope["native_status"] == "ACCOUNTED"
    assert envelope["subject_id"] == subject
    assert envelope["source_snapshot_refs"] == [public_ref]
    assert output == json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def test_cli_rejected_submission_reports_identity_and_refuses_envelope(tmp_path, capsysbinary):
    source = tmp_path / "example.json"
    raw = b'{"records": [], "records": []}'
    source.write_bytes(raw)
    arguments = [str(source), "--as-of", WORKED_REVIEW_DAY]
    assert main(["report", *arguments]) == 0
    report = json.loads(capsysbinary.readouterr().out)
    assert report["status"] == "UNACCOUNTED"
    assert report["identity"]["source_file_digest"] == sha256(raw).hexdigest()
    with pytest.raises(SystemExit, match="2"):
        main(["envelope", *arguments, "--subject", "synthetic-quotation"])
    error = capsysbinary.readouterr()
    assert error.out == b""
    assert b"cannot be enveloped" in error.err
