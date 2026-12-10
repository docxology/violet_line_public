from dataclasses import asdict, replace
from datetime import date, datetime
from itertools import permutations
import hashlib
import json

import pytest

from violet_line import (
    ConsentRecord,
    CoverageManifest,
    CoverageParty,
    EvidenceReference,
    LedgerStatus,
    CONSENT_RULES,
    UseDeclaration,
    all_invariants,
    assessment_digest,
    canonical_assessment,
    ledger_envelope,
    review_file,
    review_json,
    review_project,
    run_intake,
)
from violet_line.history import normalize
from violet_line.intake import MAX_RECORDS
from violet_line.submission import MAX_BYTES, MAX_DEPTH
from tests.test_review_contract import R1, project, statement, manifest


@pytest.mark.parametrize(
    "records", [(None,), "not a sequence", (None,) * (MAX_RECORDS + 1)]
)
def test_input_boundary_is_fail_closed(records):
    result = review_project(replace(project(), records=records), R1, as_of="2026-10-20")
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.intake_notes


@pytest.mark.parametrize(
    "change",
    [
        {"scope": []},
        {"recorded_on": 4},
        {"effective_on": "20261001"},
        {"recorded_on": "2026-10-20T00:00:00Z"},
        {"descriptors": (("unknown", "x"),)},
        {"supersedes": "s1"},
        {"provenance": "bad"},
        {"provenance": EvidenceReference("x", "r", "2026-10-01", verification="maybe")},
        {"provenance": EvidenceReference("x", "r", "2026-10-21")},
    ],
)
def test_malformed_annotation_is_dispositioned(change):
    kept, findings = run_intake((statement(**change),), as_of=date(2026, 10, 20))
    assert not kept
    assert len(findings) == 1 and findings[0].code.value != "KEPT"


@pytest.mark.parametrize(
    "change",
    [
        {"tags": ["research", None]},
        {"uses": "bad"},
        {"uses": (UseDeclaration("", "", "", ""),)},
        {"documentation": "bad"},
        {"documentation": ("bad",)},
        {"schema_version": "future"},
    ],
)
def test_malformed_project_declarations_block_applicability(change):
    result = review_project(
        replace(project((statement(),)), **change), R1, as_of="2026-10-20"
    )
    assert result.status is LedgerStatus.UNACCOUNTED
    assert not result.findings


@pytest.mark.parametrize(
    "coverage",
    [
        "bad",
        CoverageManifest((), "boundary", ("limitations",)),
        CoverageManifest(("bad",), "boundary", ("limitations",)),
        CoverageManifest(
            (CoverageParty("A", "source"), CoverageParty("A", "source")),
            "boundary",
            ("limitations",),
        ),
        CoverageManifest(
            (CoverageParty("cohort", "source", "enumerated-cohort", ("A", "B")),),
            "boundary",
            ("limits",),
        ),
        replace(manifest("A"), previous_digest="old", change_note=""),
    ],
)
def test_malformed_or_incomplete_manifest_does_not_account(coverage):
    result = review_project(
        replace(project((statement(),)), coverage=coverage), R1, as_of="2026-10-20"
    )
    assert result.status is LedgerStatus.UNACCOUNTED


def test_every_empty_registry_gate_fails():
    assert all(not check.passed for check in all_invariants(()))


def test_same_id_different_scope_and_missing_supersession_are_unresolved():
    records = (
        statement(),
        statement(scope="different"),
        statement(statement_id="s3", supersedes=("absent",)),
    )
    result = review_project(
        project(records), (replace(R1[0], conflict_sensitive=True),), as_of="2026-10-20"
    )
    assert {f.code for f in result.coverage_findings} >= {
        "DUPLICATE_STATEMENT_ID",
        "UNRESOLVED_SUPERSESSION",
    }
    assert len(result.history) == len(records)
    assert result.status is LedgerStatus.UNACCOUNTED


def test_all_state_permutations_preserve_semantic_history():
    records = tuple(
        ConsentRecord("A", state, scope="scope", recorded_on="2026-10-01")
        for state in ("DECLINED", "WITHDRAWN", "CONSENTED")
    )
    histories = {normalize(order) for order in permutations(records)}
    assert len(histories) == 1


@pytest.mark.parametrize(
    "payload",
    [
        {"description": "p", "tags": {}, "records": []},
        {
            "description": "p",
            "tags": ["research"],
            "records": [None, {"party": "A", "state": "DECLINED", "extra": "x"}],
        },
        {
            "description": "p",
            "tags": ["research"],
            "records": [
                {
                    "party": "A",
                    "state": "DECLINED",
                    "descriptors": [["audience", "internal"]],
                    "supersedes": [],
                    "provenance": {
                        "reference": "ref",
                        "recorder": "r",
                        "captured_on": "2026-10-01",
                    },
                }
            ],
            "coverage": {
                "parties": [{"party": "A", "identification_source": "source"}],
                "boundary": "b",
                "limitations": ["unknown others"],
            },
            "uses": [],
            "documentation": [],
        },
    ],
)
def test_decoded_json_forms_preserve_failures(payload):
    result = review_json(json.dumps(payload).encode(), as_of="2026-10-20")
    assert result.status is LedgerStatus.UNACCOUNTED


def test_datetime_is_not_a_calendar_day():
    with pytest.raises(TypeError):
        review_project(project(), as_of=datetime(2026, 10, 20))


def test_bad_registry_predicate_and_non_tuple_are_unscorable():
    for rules in (
        [CONSENT_RULES[0]],
        (replace(CONSENT_RULES[0], obligation="unknown"),),
    ):
        result = review_project(project(), rules, as_of="2026-10-20")
        assert result.status is LedgerStatus.UNACCOUNTED and result.registry_diagnostics


def test_malicious_looking_text_stays_json_data():
    scope = '<script>alert("x")</script>'
    result = review_project(project((statement(scope=scope),)), R1, as_of="2026-10-20")
    from violet_line import canonical_assessment

    assert json.loads(canonical_assessment(result))["history"][0]["scope"] == scope


def test_json_string_is_not_a_supersession_array():
    payload = b'{"description":"p","tags":["research"],"records":[{"party":"A","state":"DECLINED","supersedes":"s1"}]}'
    result = review_json(payload, as_of="2026-10-20")
    assert not result.history
    assert result.intake_dispositions[0].code.value == "SET_ASIDE_MALFORMED"


def test_future_submission_schema_is_explicitly_unsupported():
    result = review_json(
        b'{"schema_version":"violet.submission/future"}', as_of="2026-10-20"
    )
    assert result.report_notes == ("UNSUPPORTED_SUBMISSION_SCHEMA",)


def test_malformed_numeric_inputs_have_distinct_evidence_identity():
    a = review_project(replace(project(), records=(1.25,)), R1, as_of="2026-10-20")
    b = review_project(replace(project(), records=(2.5,)), R1, as_of="2026-10-20")
    assert (
        dict(a.identity)["raw_submission_digest"]
        != dict(b.identity)["raw_submission_digest"]
    )


def _submission_payload():
    record = statement()
    return {
        "description": "synthetic",
        "tags": ["research"],
        "records": [asdict(record)],
        "coverage": asdict(manifest("A")),
        "uses": [
            {
                "party": record.party,
                "statement_id": record.statement_id,
                "material_id": record.material_id,
                "scope": record.scope,
                "descriptors": [["audience", "internal"]],
            }
        ],
    }


def _review_bytes(payload, boundary, tmp_path, *, as_of="2026-10-20"):
    if boundary == "json":
        return review_json(payload, as_of=as_of)
    path = tmp_path / "submission.json"
    path.write_bytes(payload)
    return review_file(path, as_of=as_of)


@pytest.mark.parametrize("boundary", ["json", "file"])
@pytest.mark.parametrize(
    "element",
    [
        {"audience": "publication", "internal": "ignored"},
        {"internal": "ignored", "audience": "publication"},
        {"audience": "publication"},
        "audience",
        ["audience"],
        ["audience", "internal", "extra"],
        ["audience", 1],
    ],
)
def test_use_descriptor_elements_cannot_manufacture_scope(element, boundary, tmp_path):
    raw = _submission_payload()
    baseline = _review_bytes(json.dumps(raw).encode(), boundary, tmp_path)
    assert baseline.status is LedgerStatus.ACCOUNTED
    raw["uses"][0]["descriptors"] = [element]
    result = _review_bytes(json.dumps(raw).encode(), boundary, tmp_path)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert "malformed use declaration" in result.report_notes
    assert not result.findings
    assert result.history == baseline.history


@pytest.mark.parametrize("boundary", ["json", "file"])
def test_valid_descriptor_mismatch_requires_fresh_scope(boundary, tmp_path):
    raw = _submission_payload()
    raw["uses"][0]["descriptors"] = [["audience", "publication"]]
    result = _review_bytes(json.dumps(raw).encode(), boundary, tmp_path)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert "malformed use declaration" not in result.report_notes
    assert any(
        "FRESH_SCOPE_DOCUMENTATION_REQUIRED:A" in finding.unmet_obligations
        for finding in result.findings
    )


@pytest.mark.parametrize("boundary", ["json", "file"])
def test_object_descriptor_record_is_set_aside_not_coerced(boundary, tmp_path):
    raw = _submission_payload()
    raw["records"][0]["descriptors"] = [
        {"audience": "publication", "internal": "ignored"}
    ]
    result = _review_bytes(json.dumps(raw).encode(), boundary, tmp_path)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert not result.history
    assert result.intake_dispositions[0].code.value == "SET_ASIDE_MALFORMED"


@pytest.mark.parametrize("as_of", ["2026-02-30", "2026-02-29", "2026-13-01"])
@pytest.mark.parametrize(
    "payload",
    [
        b"{",
        b'{"schema_version":"future"}',
        b'{"description":"p","tags":["research"]}',
    ],
)
@pytest.mark.parametrize("boundary", ["json", "file"])
def test_invalid_review_day_is_an_api_error_before_decode(
    payload, as_of, boundary, tmp_path
):
    with pytest.raises(ValueError):
        _review_bytes(payload, boundary, tmp_path, as_of=as_of)


@pytest.mark.parametrize("as_of", ["2026-02-30", "2026-02-29", "2026-13-01"])
def test_invalid_review_day_is_an_api_error_before_unavailable_file(as_of, tmp_path):
    with pytest.raises(ValueError):
        review_file(tmp_path / "missing.json", as_of=as_of)


@pytest.mark.parametrize("boundary", ["json", "file"])
@pytest.mark.parametrize(
    "payload",
    [
        b"{",
        b"not-json",
        b"[]",
        b"\xff",
        b'{"schema_version":"future"}',
        b'{"uses":[{}]}',
        b'{"description":"a","description":"b"}',
        b'{"description":NaN}',
        b"[" * (MAX_DEPTH + 2) + b"0" + b"]" * (MAX_DEPTH + 2),
    ],
)
def test_rejected_available_bytes_retain_exact_identity(payload, boundary, tmp_path):
    result = _review_bytes(payload, boundary, tmp_path)
    replay = _review_bytes(payload, boundary, tmp_path)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.evaluated_as_of == "2026-10-20"
    assert result.report_notes
    assert dict(result.identity) == {
        "source_file_digest": hashlib.sha256(payload).hexdigest()
    }
    assert canonical_assessment(result) == canonical_assessment(replay)
    assert assessment_digest(result) == assessment_digest(replay)
    assert not result.registry_digest
    with pytest.raises(ValueError, match="no registry digest"):
        ledger_envelope(result, "unused", "synthetic")


@pytest.mark.parametrize("boundary", ["json", "file"])
def test_distinct_rejected_bytes_have_distinct_archived_identity(boundary, tmp_path):
    first = _review_bytes(b"{", boundary, tmp_path)
    second = _review_bytes(b"not-json", boundary, tmp_path)
    assert first.report_notes == second.report_notes
    assert canonical_assessment(first) != canonical_assessment(second)
    assert assessment_digest(first) != assessment_digest(second)


@pytest.mark.parametrize("boundary", ["json", "file"])
@pytest.mark.parametrize(
    "length", [MAX_BYTES - 1, MAX_BYTES, MAX_BYTES + 1, MAX_BYTES + 73]
)
def test_source_identity_stops_at_complete_byte_bound(length, boundary, tmp_path):
    payload = b" " * length
    result = _review_bytes(payload, boundary, tmp_path)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.report_notes[0].startswith("DECODE_FAILURE")
    assert result.evaluated_as_of == "2026-10-20"
    if length <= MAX_BYTES:
        assert (
            dict(result.identity)["source_file_digest"]
            == hashlib.sha256(payload).hexdigest()
        )
    else:
        assert not result.identity
    assert not result.registry_digest
    with pytest.raises(ValueError, match="no registry digest"):
        ledger_envelope(result, "unused", "synthetic")


def test_unavailable_file_has_valid_day_but_no_invented_byte_identity(tmp_path):
    result = review_file(tmp_path / "missing.json", as_of="2026-10-20")
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.evaluated_as_of == "2026-10-20"
    assert result.report_notes == ("FILE_UNAVAILABLE",)
    assert not result.identity and not result.registry_digest
    with pytest.raises(ValueError, match="no registry digest"):
        ledger_envelope(result, "unused", "synthetic")
