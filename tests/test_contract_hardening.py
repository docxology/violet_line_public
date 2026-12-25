"""Contract-boundary hardening: envelopes, privacy export, invariants, JSON."""

from __future__ import annotations

from dataclasses import replace

import pytest

from violet_line import (
    AffectedProject,
    ConsentRecord,
    RestrictedEvidence,
    __version__,
    all_invariants,
    check_evidence_labels_matchable,
    check_rule_fields_populated,
    check_rule_ids_distinct,
    check_rule_tags_reachable,
    envelope_matches_assessment,
    invariants_hold,
    ledger_envelope,
    public_scope_export,
    review_project,
)
from violet_line.enums import LedgerStatus, RuleKind
from violet_line.intake import MAX_TEXT
from violet_line.records import ConsentRule


def _assessment(as_of: str = "2026-10-20"):
    return review_project(
        AffectedProject("p", tags=frozenset({"research"})), as_of=as_of
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "ACCOUNTED"},
        {"registry_digest": ""},
        {"registry_digest": 7},
        {"registry_digest": b"digest"},
        {"registry_digest": "\ud800"},
        {"evaluated_as_of": ""},
        {"evaluated_as_of": "20261020"},
        {"evaluated_as_of": "2026-02-30"},
        {"evaluated_as_of": 20261020},
        {"identity": ()},
        {"identity": (("schema_version", "x"),)},
        {"identity": (("registry_version", "9.9.9"),)},
        {"identity": (("registry_version",),)},
        {"identity": 7},
    ],
)
def test_envelope_builder_rejects_malformed_assessment(changes) -> None:
    assessment = replace(_assessment(), **changes)
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, "subject")


@pytest.mark.parametrize(
    "assessment",
    [None, "assessment", {}, object()],
)
def test_envelope_builder_requires_assessment_record(assessment) -> None:
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, "subject")


@pytest.mark.parametrize(
    "version",
    ["", "  \t\n", "\ud800", None, 7, b"0.6.0"],
)
def test_envelope_builder_rejects_malformed_registry_version(version) -> None:
    with pytest.raises(ValueError):
        ledger_envelope(_assessment(), version, "subject")


def test_envelope_builder_rejects_non_ledger_status() -> None:
    assessment = replace(_assessment(), status="ACCOUNTED")
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, "subject")


def test_envelope_matches_requires_identity_and_digests() -> None:
    assessment = _assessment()
    envelope = ledger_envelope(assessment, __version__, "subject")
    assert envelope_matches_assessment(envelope, assessment)

    assert not envelope_matches_assessment(envelope, replace(assessment, identity=()))
    assert not envelope_matches_assessment(
        envelope,
        replace(assessment, identity=(("registry_version", "other"),)),
    )
    assert not envelope_matches_assessment(
        replace(envelope, registry_digest=""), assessment
    )
    assert not envelope_matches_assessment(
        envelope, replace(assessment, registry_digest="")
    )
    assert not envelope_matches_assessment(
        replace(envelope, registry_digest=""), replace(assessment, registry_digest="")
    )
    assert not envelope_matches_assessment(
        envelope, replace(assessment, status="ACCOUNTED")
    )


def test_privacy_export_schema_state_and_retirement() -> None:
    old = ConsentRecord(
        "A",
        "CONSENTED",
        scope="publication",
        recorded_on="2026-10-01",
        statement_id="s1",
        material_id="m1",
        descriptors=(("purpose", "synthetic"),),
    )
    new = ConsentRecord(
        "A",
        "DECLINED",
        scope="publication",
        recorded_on="2026-10-02",
        statement_id="s2",
        material_id="m1",
        supersedes=("s1",),
    )
    assessment = review_project(
        AffectedProject("p", (old, new), frozenset({"research"})),
        as_of="2026-10-20",
    )
    exported = public_scope_export(assessment, ["s1"])
    assert exported["schema_version"] == "violet.scope-notice/1.1"
    assert set(exported) == {
        "schema_version",
        "review_ref",
        "review_identity",
        "status",
        "notices",
        "nonclaim",
    }
    notice = exported["notices"][0]
    assert notice["state"] == "CONSENTED"
    assert notice["retired"] is True
    assert notice["scope"] == "publication"
    assert notice["material_id"] == "m1"
    assert notice["descriptors"] == [("purpose", "synthetic")]

    replacement = public_scope_export(assessment, ("s2",))["notices"][0]
    assert replacement["state"] == "DECLINED"
    assert replacement["retired"] is False


def test_privacy_export_retirement_requires_valid_supersession() -> None:
    old = ConsentRecord(
        "A",
        "CONSENTED",
        scope="publication",
        recorded_on="2026-10-01",
        statement_id="s1",
        material_id="m1",
    )
    same_day = ConsentRecord(
        "A",
        "DECLINED",
        scope="publication",
        recorded_on="2026-10-01",
        statement_id="s2",
        material_id="m1",
        supersedes=("s1",),
    )
    assessment = review_project(
        AffectedProject("p", (old, same_day), frozenset({"research"})),
        as_of="2026-10-20",
    )
    notice = public_scope_export(assessment, ("s1",))["notices"][0]
    assert notice["retired"] is False


@pytest.mark.parametrize(
    "statement_ids",
    [
        "s1",
        b"s1",
        {"s1": "value"},
        {"s1"},
        None,
        (),
        [],
        ["s1", ""],
        ["s1", "  \t"],
        ["s1", "\ud800"],
        ["s1", None],
        [7],
    ],
)
def test_privacy_export_rejects_malformed_statement_ids(statement_ids) -> None:
    record = ConsentRecord(
        "A",
        "CONSENTED",
        scope="publication",
        recorded_on="2026-10-01",
        statement_id="s1",
        material_id="m1",
    )
    assessment = review_project(
        AffectedProject("p", (record,), frozenset({"research"})),
        as_of="2026-10-20",
    )
    with pytest.raises(ValueError):
        public_scope_export(assessment, statement_ids)


def test_privacy_export_rejects_missing_and_ambiguous_statement_ids() -> None:
    first = ConsentRecord(
        "A",
        "CONSENTED",
        scope="publication",
        recorded_on="2026-10-01",
        statement_id="dup",
        material_id="m1",
    )
    second = ConsentRecord(
        "A",
        "DECLINED",
        scope="publication",
        recorded_on="2026-10-02",
        statement_id="dup",
        material_id="m1",
    )
    ambiguous = review_project(
        AffectedProject("p", (first, second), frozenset({"research"})),
        as_of="2026-10-20",
    )
    with pytest.raises(ValueError):
        public_scope_export(ambiguous, ("dup",))
    with pytest.raises(ValueError):
        public_scope_export(ambiguous, ("absent",))


@pytest.mark.parametrize(
    "until",
    ["", "not-a-date", "2026-02-30", "2026-1-01", "20261020", None, 20270101],
)
def test_restricted_evidence_rejects_invalid_retention_date(until) -> None:
    with pytest.raises(ValueError):
        RestrictedEvidence(
            "restricted:source",
            "private body",
            frozenset({"reviewer"}),
            until,
        )


def test_restricted_evidence_valid_retention_preserves_access_views() -> None:
    evidence = RestrictedEvidence(
        "restricted:source",
        "private body",
        frozenset({"reviewer"}),
        "2027-01-01",
    )
    assert evidence.resolve("reviewer") == "private body"
    with pytest.raises(PermissionError):
        evidence.resolve("recipient")
    assert replace(evidence, tombstone=True).resolve("reviewer") == "TOMBSTONE"


def _rule(**overrides) -> ConsentRule:
    values = dict(
        id="r",
        title="t",
        wire="w",
        tags=frozenset({"research"}),
        required_evidence=("e",),
        kind=RuleKind.NAMING,
    )
    values.update(overrides)
    return ConsentRule(**values)


@pytest.mark.parametrize(
    "overrides",
    [
        {"obligation": "unknown"},
        {"obligation": None},
        {"obligation": ["recording"]},
        {"require_provenance": 1},
        {"require_provenance": "yes"},
        {"conflict_sensitive": 0},
        {"conflict_sensitive": None},
        {"id": "i" * (MAX_TEXT + 1)},
        {"id": "bad\ud800"},
        {"title": "t" * (MAX_TEXT + 1)},
        {"wire": "wire\ud800"},
        {"required_evidence": ("e" * (MAX_TEXT + 1),)},
        {"required_evidence": ("\ud800",)},
    ],
)
def test_fields_check_agrees_with_evaluator_rejection(overrides) -> None:
    bad = (_rule(**overrides),)
    checks = all_invariants(bad)
    assert len(checks) == 7
    by_name = {check.name: check for check in checks}
    assert not by_name["rule_fields_populated"].passed
    assert not invariants_hold(bad)
    assessment = review_project(
        AffectedProject("p", tags=frozenset({"research"})),
        bad,
        as_of="2026-10-20",
    )
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert not assessment.registry_digest
    assert assessment.registry_diagnostics


def test_fields_check_accepts_default_rule() -> None:
    assert check_rule_fields_populated((_rule(),)).passed


def test_checks_safe_on_mixed_and_unhashable_fields() -> None:
    bad_ids = check_rule_ids_distinct((_rule(id=["unhashable"]),))
    assert not bad_ids.passed

    mixed_tags = check_rule_tags_reachable((_rule(tags=frozenset({"research", 1})),))
    assert not mixed_tags.passed
    non_frozen_tags = check_rule_tags_reachable((_rule(tags=["research"]),))
    assert not non_frozen_tags.passed

    unhashable_labels = check_evidence_labels_matchable(
        (_rule(required_evidence=("e", ["bad"])),)
    )
    assert not unhashable_labels.passed
    mixed_labels = check_evidence_labels_matchable(
        (_rule(required_evidence=("e", 1, 1)),)
    )
    assert not mixed_labels.passed

    malformed = (
        _rule(
            id=[],
            tags=["research"],
            required_evidence=([],),
        ),
    )
    checks = all_invariants(malformed)  # type: ignore[arg-type]
    assert len(checks) == 7
    assert not invariants_hold(malformed)  # type: ignore[arg-type]
