"""Core review semantics hardening regressions."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
import json

import pytest

from violet_line import (
    ConsentRecord,
    CoverageManifest,
    CoverageParty,
    Documentation,
    EvidenceReference,
    IntakeCode,
    LedgerStatus,
    UseDeclaration,
    review_json,
    review_project,
    run_intake,
)
from violet_line.coverage import coverage_findings
from violet_line.evaluator import _resolve_review_date
from violet_line.history import history_findings, normalize
from violet_line.identity import digest
from violet_line.serialization import registry_digest
from violet_line.submission import MAX_DEPTH
from tests.test_review_contract import R1, manifest, project, statement

D = "2026-10-20"
DAY = date(2026, 10, 20)


def test_padded_party_identifiers_match_across_record_manifest_use_documentation() -> (
    None
):
    record = statement(party="  A  ")
    use = UseDeclaration(
        " A ",
        record.statement_id,
        record.material_id,
        record.scope,
        record.descriptors,
        "recipient",
        "notice:s1",
    )
    coverage = CoverageManifest(
        (CoverageParty("  A  ", "synthetic roster"),),
        "synthetic project",
        ("declared set only; unknown populations remain unknown",),
    )
    documentation = (Documentation(" A ", "intermediary_note", "restricted:note"),)
    rules = (
        replace(R1[0], id="scope-checked", obligation="scope"),
        replace(R1[0], id="downstream-checked", obligation="downstream"),
        replace(R1[0], id="intermediary-checked", obligation="intermediaries"),
    )
    p = replace(
        project((record,), uses=(use,), documentation=documentation),
        coverage=coverage,
    )
    result = review_project(p, rules, as_of=D)
    assert result.status is LedgerStatus.ACCOUNTED
    assert tuple(r.party for r in result.history) == ("A",)
    assert result.intake_dispositions[0].party == "A"
    assert not any(
        finding.code in {"MISSING_PARTY_RECORD", "DUPLICATE_MANIFEST_PARTY"}
        for finding in result.coverage_findings
    )


def test_intake_findings_trim_usable_party_for_kept_and_set_aside() -> None:
    kept, findings = run_intake(
        (
            ConsentRecord("  A  ", "CONSENTED"),
            ConsentRecord("  B  ", "maybe"),
            ConsentRecord("  C  ", "CONSENTED", recorded_on="2026-10-30"),
        ),
        as_of=DAY,
    )
    assert len(kept) == 1
    assert [finding.party for finding in findings] == ["A", "B", "C"]


def test_coverage_trims_party_keys_for_duplicates_and_missing_records() -> None:
    duplicate = CoverageManifest(
        (
            CoverageParty(" A ", "roster"),
            CoverageParty("A", "roster"),
        ),
        "boundary",
        ("limitation",),
    )
    assert any(
        finding.code == "DUPLICATE_MANIFEST_PARTY"
        for finding in coverage_findings(duplicate, ())
    )
    missing = CoverageManifest(
        (CoverageParty("cohort", "roster", "enumerated-cohort", (" B ",)),),
        "boundary",
        ("limitation",),
    )
    assert any(
        finding.code == "MISSING_PARTY_RECORD" and finding.party == "B"
        for finding in coverage_findings(missing, ())
    )


def test_empty_material_withdrawal_blocks_material_specific_use() -> None:
    consent = statement()
    withdrawal = ConsentRecord(
        "A",
        "WITHDRAWN",
        scope="not included",
        recorded_on="2026-10-02",
        statement_id="s2",
        material_id="",
    )
    use = UseDeclaration(
        "A",
        consent.statement_id,
        consent.material_id,
        consent.scope,
        consent.descriptors,
    )
    result = review_project(
        project((consent, withdrawal), uses=(use,)),
        (replace(R1[0], obligation="scope"),),
        as_of=D,
    )
    assert result.status is LedgerStatus.UNACCOUNTED
    gaps = {gap for finding in result.findings for gap in finding.unmet_obligations}
    assert "REFUSAL_OR_WITHDRAWAL_REQUIRES_REVIEW:A" in gaps


def test_empty_material_withdrawal_is_not_validly_superseded_across_material_boundary() -> (
    None
):
    withdrawal = statement(
        "WITHDRAWN",
        statement_id="s1",
        material_id="",
        recorded_on="2026-10-01",
        supersedes=(),
    )
    consent = statement(
        statement_id="s2",
        recorded_on="2026-10-02",
        supersedes=("s1",),
    )
    use = UseDeclaration(
        "A",
        consent.statement_id,
        consent.material_id,
        consent.scope,
        consent.descriptors,
    )
    result = review_project(
        project((withdrawal, consent), uses=(use,)),
        (replace(R1[0], obligation="scope"),),
        as_of=D,
    )
    assert result.status is LedgerStatus.UNACCOUNTED
    gaps = {gap for finding in result.findings for gap in finding.unmet_obligations}
    assert "REFUSAL_OR_WITHDRAWAL_REQUIRES_REVIEW:A" in gaps
    assert any(gap.startswith("UNRESOLVED_SUPERSESSION:") for gap in gaps)


def test_duplicate_statement_ids_across_parties_and_ambiguous_supersession() -> None:
    records = (
        statement(party="A", statement_id="shared"),
        statement(party="B", state="DECLINED", statement_id="shared"),
        statement(party="C", statement_id="c1", supersedes=("shared",)),
    )
    result = review_project(
        project(records, ("A", "B", "C")),
        (replace(R1[0], conflict_sensitive=True),),
        as_of=D,
    )
    duplicates = {
        (finding.party, finding.detail)
        for finding in result.coverage_findings
        if finding.code == "DUPLICATE_STATEMENT_ID"
    }
    assert duplicates == {("A", "shared"), ("B", "shared")}
    assert any(
        finding.code == "UNRESOLVED_SUPERSESSION"
        and finding.party == "C"
        and finding.detail == "shared"
        for finding in result.coverage_findings
    )
    assert result.status is LedgerStatus.UNACCOUNTED


def test_history_marks_unverified_third_party_authority_as_unverified_evidence() -> (
    None
):
    record = statement(
        provenance=EvidenceReference(
            reference="restricted:source",
            recorder="recorder",
            captured_on="2026-10-01",
            authority="unverified-third-party",
            verification="verified",
        )
    )
    findings = history_findings(normalize((record,)))
    assert any(
        finding.code == "UNVERIFIED_EVIDENCE" and finding.party == "A"
        for finding in findings
    )


def test_history_conflict_treats_empty_material_as_unspecified_boundary() -> None:
    history = normalize(
        (
            ConsentRecord(
                "A",
                "CONSENTED",
                scope="scope",
                material_id="material-a",
                recorded_on="2026-10-01",
            ),
            ConsentRecord(
                "A",
                "DECLINED",
                scope="scope",
                material_id="",
                recorded_on="2026-10-01",
            ),
        )
    )
    findings = history_findings(history)
    assert any(
        finding.code == "UNRESOLVED_CONFLICT" and finding.party == "A"
        for finding in findings
    )


def test_malformed_project_preserves_registry_diagnostics_and_identity() -> None:
    malformed = {"description": "not a project"}
    blocked = review_project(malformed, (), as_of=D)  # type: ignore[arg-type]
    assert blocked.status is LedgerStatus.UNACCOUNTED
    assert blocked.report_notes == ("malformed project",)
    assert blocked.history == ()
    assert blocked.coverage_findings == ()
    assert blocked.findings == ()
    assert blocked.intake_dispositions == ()
    assert blocked.registry_diagnostics
    assert any("empty registry" in note for note in blocked.registry_diagnostics)
    assert any("empty registry" in note for note in blocked.intake_notes)
    assert blocked.intake_notes[0] == "malformed project"
    assert not blocked.registry_digest
    identity = dict(blocked.identity)
    assert identity["project_digest"] == digest(malformed)
    assert identity["coverage_manifest_digest"] == digest(None)
    assert identity["raw_submission_digest"] == digest(None)
    assert identity["normalized_history_digest"] == digest(())
    assert identity["review_date"] == D
    valid = review_project(malformed, R1, as_of=D)  # type: ignore[arg-type]
    assert valid.status is LedgerStatus.UNACCOUNTED
    assert valid.report_notes == ("malformed project",)
    assert valid.registry_digest == registry_digest(R1)
    assert valid.registry_diagnostics == ()


def test_malformed_project_still_validates_review_day() -> None:
    with pytest.raises(ValueError):
        review_project(None, R1, as_of="not-a-date")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        review_project(None, R1, as_of=20261020)  # type: ignore[arg-type]


def test_boundary_failure_does_not_add_empty_scan_notes() -> None:
    p = replace(project(), records="not a sequence")
    result = review_project(p, R1, as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.findings == ()
    assert any(
        note.startswith("INPUT_BOUNDARY_FAILURE") for note in result.intake_notes
    )
    assert not any("empty consent scan set" in note for note in result.intake_notes)
    assert not any(
        "every submitted record was set aside by intake" in note
        for note in result.intake_notes
    )


def test_intake_validates_all_date_types_before_parsing_or_future() -> None:
    future = "2026-11-01"
    cases = [
        (
            ConsentRecord("A", "CONSENTED", recorded_on=future, effective_on=123),
            IntakeCode.SET_ASIDE_MALFORMED,
        ),
        (
            ConsentRecord("A", "CONSENTED", recorded_on=123, effective_on="not-a-date"),
            IntakeCode.SET_ASIDE_MALFORMED,
        ),
        (
            ConsentRecord(
                "A", "CONSENTED", recorded_on=future, effective_on="20261001"
            ),
            IntakeCode.SET_ASIDE_UNREADABLE_DATE,
        ),
        (
            ConsentRecord(
                "A",
                "CONSENTED",
                recorded_on=future,
                provenance=EvidenceReference("ref", "recorder", "not-a-date"),
            ),
            IntakeCode.SET_ASIDE_UNREADABLE_DATE,
        ),
        (
            ConsentRecord(
                "A",
                "CONSENTED",
                recorded_on=future,
                provenance=EvidenceReference("ref", "recorder", 123),
            ),
            IntakeCode.SET_ASIDE_MALFORMED,
        ),
        (
            ConsentRecord(
                "A", "CONSENTED", recorded_on="2026-10-19", effective_on=future
            ),
            IntakeCode.SET_ASIDE_FUTURE_DATE,
        ),
        (
            ConsentRecord(
                "A", "CONSENTED", recorded_on=future, effective_on="2026-10-19"
            ),
            IntakeCode.SET_ASIDE_FUTURE_DATE,
        ),
    ]
    for record, expected in cases:
        kept, findings = run_intake((record,), as_of=DAY)
        assert not kept
        assert findings[0].code is expected


def test_malformed_json_records_keep_trimmed_party_and_distinct_identity() -> None:
    payload = {
        "description": "p",
        "tags": ["research"],
        "records": [
            {"party": "  A  ", "state": "CONSENTED", "extra": "x"},
            {"party": "  B  "},
            {"party": "  C  ", "state": "CONSENTED", "provenance": {"bad": "shape"}},
            {"party": "  D  ", "state": "CONSENTED", "descriptors": {"audience": "x"}},
            "not-an-object",
        ],
    }
    result = review_json(json.dumps(payload).encode("utf-8"), as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert [d.party for d in result.intake_dispositions] == ["A", "B", "C", "D", ""]
    assert all(
        d.code is IntakeCode.SET_ASIDE_MALFORMED for d in result.intake_dispositions
    )
    assert result.history == ()

    def payload_for(extra: str) -> bytes:
        return json.dumps(
            {
                "description": "p",
                "tags": ["research"],
                "records": [{"party": "A", "state": "CONSENTED", "extra": extra}],
            }
        ).encode("utf-8")

    first = review_json(payload_for("x"), as_of=D)
    second = review_json(payload_for("y"), as_of=D)
    assert (
        dict(first.identity)["raw_submission_digest"]
        != dict(second.identity)["raw_submission_digest"]
    )
    assert (
        dict(first.identity)["project_digest"]
        != dict(second.identity)["project_digest"]
    )


def test_coverage_rejects_surrogate_and_overlong_notes_without_previous_digest() -> (
    None
):
    base = manifest("A")
    candidates = (
        replace(base, previous_digest="", change_note="\ud800"),
        replace(base, previous_digest="", change_note="x" * 5000),
        replace(base, previous_digest="", change_note=123),  # type: ignore[arg-type]
        replace(base, previous_digest="old", change_note=""),
        replace(base, previous_digest="\ud800", change_note="changed"),
    )
    for candidate in candidates:
        findings = coverage_findings(candidate, ())
        assert any(finding.code == "MALFORMED_MANIFEST" for finding in findings)
    result = review_project(
        replace(project((statement(),)), coverage=candidates[0]),
        R1,
        as_of=D,
    )
    assert result.status is LedgerStatus.UNACCOUNTED
    assert any(f.code == "MALFORMED_MANIFEST" for f in result.coverage_findings)


def test_coverage_individual_members_cohort_duplicates_representation_and_bounds() -> (
    None
):
    individual = CoverageManifest(
        (CoverageParty("A", "roster", "individual", ("B",)),),
        "boundary",
        ("limitation",),
    )
    assert any(
        finding.code == "MALFORMED_MANIFEST"
        for finding in coverage_findings(individual, ())
    )
    cohorts = CoverageManifest(
        (
            CoverageParty(" cohort ", "roster", "enumerated-cohort", ("A",)),
            CoverageParty("cohort", "roster", "enumerated-cohort", ("B",)),
        ),
        "boundary",
        ("limitation",),
    )
    assert any(
        finding.code == "DUPLICATE_MANIFEST_PARTY"
        for finding in coverage_findings(cohorts, ())
    )
    representative = CoverageManifest(
        (CoverageParty("group", "roster", "representative-assertion", (" A ",)),),
        "boundary",
        ("limitation",),
    )
    findings = coverage_findings(representative, ())
    assert any(
        finding.code == "REPRESENTATION_UNRESOLVED" and finding.party == "group"
        for finding in findings
    )
    assert any(
        finding.code == "MISSING_PARTY_RECORD" and finding.party == "A"
        for finding in findings
    )
    assert any(
        finding.code == "MISSING_PARTY_RECORD" and finding.party == "group"
        for finding in findings
    )
    oversized = CoverageManifest(
        (
            CoverageParty(
                "left",
                "roster",
                "enumerated-cohort",
                tuple(f"l{i}" for i in range(600)),
            ),
            CoverageParty(
                "right",
                "roster",
                "enumerated-cohort",
                tuple(f"r{i}" for i in range(600)),
            ),
        ),
        "boundary",
        ("limitation",),
    )
    assert any(
        finding.code == "MALFORMED_MANIFEST"
        for finding in coverage_findings(oversized, ())
    )


def _nested_payload(depth: int) -> bytes:
    nested = "[" * depth + "0" + "]" * depth
    return (
        '{"description":"p","tags":["research"],"records":[' + nested + "]}"
    ).encode("utf-8")


def test_nesting_pre_scan_rejects_before_decode_and_ignores_string_brackets() -> None:
    allowed = review_json(_nested_payload(MAX_DEPTH - 2), as_of=D)
    rejected = review_json(_nested_payload(MAX_DEPTH - 1), as_of=D)
    assert allowed.intake_dispositions
    assert allowed.intake_dispositions[0].code is IntakeCode.SET_ASIDE_MALFORMED
    assert not allowed.report_notes[0].startswith("DECODE_FAILURE")
    assert rejected.report_notes[0].startswith("DECODE_FAILURE")
    assert rejected.intake_dispositions == ()
    wiggly = {
        "description": "[" * 40 + "]" * 40,
        "tags": ["research"],
        "records": [
            {
                "party": "A",
                "state": "DECLINED",
                "scope": "[" * 400 + "]" * 400,
            }
        ],
    }
    brackets_in_strings = review_json(json.dumps(wiggly).encode("utf-8"), as_of=D)
    assert not brackets_in_strings.report_notes[0].startswith("DECODE_FAILURE")


def test_review_json_requires_bytes_payload() -> None:
    with pytest.raises(TypeError):
        review_json("{}", as_of=D)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        review_json(None, as_of=D)  # type: ignore[arg-type]


def test_non_object_documentation_entry_is_decode_failure() -> None:
    payload = b'{"description":"p","tags":["research"],"documentation":[[]]}'
    result = review_json(payload, as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.report_notes and result.report_notes[0].startswith("DECODE_FAILURE")


def test_shared_review_date_resolution_alias() -> None:
    assert _resolve_review_date(DAY) is DAY
    assert _resolve_review_date("2026-10-20") == DAY
    with pytest.raises(TypeError):
        _resolve_review_date(20261020)  # type: ignore[arg-type]
