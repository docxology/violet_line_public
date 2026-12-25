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
    source.write_bytes(
        files("violet_line").joinpath("affected-parties.json").read_bytes()
    )
    arguments = [str(source), "--as-of", WORKED_REVIEW_DAY]
    assert main(["report", *arguments]) == 0
    report = capsysbinary.readouterr().out
    assessment = review_file(source, as_of=WORKED_REVIEW_DAY)
    assert report == canonical_assessment(assessment).encode("utf-8")

    subject = "synthetic-quotation-é"
    public_ref = "https://example.org/synthetic-fixture"
    assert (
        main(["envelope", *arguments, "--subject", subject, "--source-ref", public_ref])
        == 0
    )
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


def test_cli_rejected_submission_reports_identity_and_refuses_envelope(
    tmp_path, capsysbinary
):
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


def test_cli_version_prints_package_version(capsys):
    with pytest.raises(SystemExit) as caught:
        main(["--version"])
    assert caught.value.code == 0
    captured = capsys.readouterr()
    assert __version__ in captured.out
    assert captured.err == ""


@pytest.mark.parametrize("command", ["report", "envelope"])
def test_cli_invalid_as_of_exits_two_without_output(tmp_path, capsysbinary, command):
    source = _valid_submission(tmp_path)
    arguments = [command, str(source), "--as-of", "2026-02-30"]
    if command == "envelope":
        arguments += ["--subject", "synthetic-subject"]
    with pytest.raises(SystemExit, match="2"):
        main(arguments)
    captured = capsysbinary.readouterr()
    assert captured.out == b""
    assert captured.err


def test_cli_missing_file_report_and_envelope(tmp_path, capsysbinary):
    missing = tmp_path / "missing.json"
    assert main(["report", str(missing), "--as-of", "2026-10-20"]) == 0
    output = capsysbinary.readouterr().out
    assert not output.endswith(b"\n")
    report = json.loads(output)
    assert report["status"] == "UNACCOUNTED"
    assert report["report_notes"] == ["FILE_UNAVAILABLE"]
    with pytest.raises(SystemExit, match="2"):
        main(
            [
                "envelope",
                str(missing),
                "--as-of",
                "2026-10-20",
                "--subject",
                "synthetic-subject",
            ]
        )
    captured = capsysbinary.readouterr()
    assert captured.out == b""
    assert b"cannot be enveloped" in captured.err


def test_cli_envelope_multiple_source_refs_canonical_bytes(tmp_path, capsysbinary):
    source = _valid_submission(tmp_path)
    assert (
        main(
            [
                "envelope",
                str(source),
                "--as-of",
                "2026-10-20",
                "--subject",
                "synthetic-subject",
                "--source-ref",
                "ref:z",
                "--source-ref",
                "ref:a",
            ]
        )
        == 0
    )
    output = capsysbinary.readouterr().out
    assert not output.endswith(b"\n")
    envelope = json.loads(output)
    assert envelope["source_snapshot_refs"] == ["ref:z", "ref:a"]
    assert output == json.dumps(
        envelope, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


@pytest.mark.parametrize("kind", ["subject", "reference"])
def test_cli_envelope_rejects_lone_surrogate(tmp_path, capsysbinary, kind):
    source = _valid_submission(tmp_path)
    if kind == "subject":
        arguments = [
            "envelope",
            str(source),
            "--as-of",
            "2026-10-20",
            "--subject",
            "bad\ud800",
        ]
    else:
        arguments = [
            "envelope",
            str(source),
            "--as-of",
            "2026-10-20",
            "--subject",
            "synthetic-subject",
            "--source-ref",
            "ref:\ud800",
        ]
    with pytest.raises(SystemExit, match="2"):
        main(arguments)
    captured = capsysbinary.readouterr()
    assert captured.out == b""
    assert captured.err


def test_cli_envelope_refuses_unscorable_assessment(tmp_path, capsysbinary):
    source = tmp_path / "broken.json"
    source.write_bytes(b"{")
    assert main(["report", str(source), "--as-of", "2026-10-20"]) == 0
    report = json.loads(capsysbinary.readouterr().out)
    assert report["status"] == "UNACCOUNTED"
    assert not report["registry_digest"]
    with pytest.raises(SystemExit, match="2"):
        main(
            [
                "envelope",
                str(source),
                "--as-of",
                "2026-10-20",
                "--subject",
                "synthetic-subject",
            ]
        )
    captured = capsysbinary.readouterr()
    assert captured.out == b""
    assert b"cannot be enveloped" in captured.err


@pytest.mark.parametrize(
    "template",
    [
        ["report"],
        ["report", "{source}"],
        ["envelope", "{source}", "--as-of", "2026-10-20"],
        ["envelope", "--as-of", "2026-10-20", "--subject", "synthetic-subject"],
    ],
)
def test_cli_missing_required_arguments_exit_two(tmp_path, capsysbinary, template):
    source = _valid_submission(tmp_path)
    arguments = [str(source) if part == "{source}" else part for part in template]
    with pytest.raises(SystemExit, match="2"):
        main(arguments)
    captured = capsysbinary.readouterr()
    assert captured.out == b""
    assert captured.err
