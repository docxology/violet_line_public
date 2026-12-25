"""The executable review: verdicts, fail-closed paths, negative controls."""

from __future__ import annotations

from datetime import date

import pytest

from violet_line import (
    AffectedProject,
    ConsentRecord,
    LedgerStatus,
    RuleKind,
    RuleStatus,
    review_project,
)
from violet_line.records import ConsentRule as CR

D = date(2026, 8, 29)


def test_clean_project_is_accounted(clean_project) -> None:
    assessment = review_project(clean_project, as_of=D)
    assert assessment.status is LedgerStatus.ACCOUNTED
    assert assessment.findings
    assert all(f.status is RuleStatus.ACCOUNTED for f in assessment.findings)


def test_unrecorded_party_is_unaccounted(silent_project) -> None:
    assessment = review_project(silent_project, as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    unrecorded_findings = [
        f for f in assessment.findings if f.status is RuleStatus.UNACCOUNTED
    ]
    assert unrecorded_findings
    assert any(
        "UNRECORDED" in reason for f in unrecorded_findings for reason in f.reasons
    )


def test_empty_scan_fails_closed() -> None:
    project = AffectedProject(description="Empty ledger", tags=frozenset({"research"}))
    assessment = review_project(project, as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    # Every applicable rule is unaccounted with no kept records behind it —
    # the fail-closed reading, not an empty pass.
    assert assessment.findings
    assert all(f.status is RuleStatus.UNACCOUNTED for f in assessment.findings)
    assert any("empty consent scan set" in note for note in assessment.intake_notes)


def test_fully_set_aside_fails_closed() -> None:
    project = AffectedProject(
        description="Bad submissions",
        tags=frozenset({"research"}),
        records=(ConsentRecord("a", "maybe"),),
    )
    assessment = review_project(project, as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert any("set aside" in note for note in assessment.intake_notes)


def test_blank_description_blocks_with_note() -> None:
    project = AffectedProject(description="   ", tags=frozenset({"research"}))
    assessment = review_project(project, as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert any("description" in note for note in assessment.intake_notes)


def test_out_of_scope_is_an_outcome() -> None:
    from dataclasses import replace
    from violet_line import CONSENT_RULES

    project = AffectedProject(description="Solo writing", tags=frozenset({"writing"}))
    assessment = review_project(
        project, (replace(CONSENT_RULES[0], tags=frozenset({"data"})),), as_of=D
    )
    assert assessment.status is LedgerStatus.OUT_OF_SCOPE


def test_bad_registry_shape_fails_closed() -> None:
    bad = (CR("x", "t", "w", frozenset({"research"}), ("e",), "NOT_A_KIND"),)
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, rules=bad, as_of=D)  # type: ignore[arg-type]
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert assessment.findings == ()
    assert any("not safe to score" in note for note in assessment.intake_notes)


def test_duplicate_id_registry_fails_closed() -> None:
    rule = CR("dup", "t", "w", frozenset({"research"}), ("e",), RuleKind.NAMING)
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, rules=(rule, rule), as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert any("duplicate id" in note for note in assessment.intake_notes)


def test_empty_registry_is_unscorable() -> None:
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, rules=(), as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert assessment.registry_diagnostics


def test_as_of_string_and_date_agree(clean_project) -> None:
    a = review_project(clean_project, as_of=D)
    b = review_project(clean_project, as_of="2026-08-29")
    assert a.status is b.status
    assert a.evaluated_as_of == b.evaluated_as_of


def test_bad_as_of_raises() -> None:
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    with pytest.raises(ValueError):
        review_project(project, as_of="not-a-date")


def test_digest_pinned_on_assessment(clean_project, registry_digest_value) -> None:
    assessment = review_project(clean_project, as_of=D)
    assert assessment.registry_digest == registry_digest_value


def test_deterministic_repeat(clean_project) -> None:
    from violet_line import canonical_assessment

    first = canonical_assessment(review_project(clean_project, as_of=D))
    second = canonical_assessment(review_project(clean_project, as_of=D))
    assert first == second


def test_bad_as_of_type_raises() -> None:
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    with pytest.raises(TypeError):
        review_project(project, as_of=20260829)  # type: ignore[arg-type]


def test_non_rule_registry_entry_fails_closed() -> None:
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(
        project,
        rules=("not-a-rule",),
        as_of=D,  # type: ignore[list-item]
    )
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert assessment.findings == ()
    assert any("not a ConsentRule" in note for note in assessment.intake_notes)


def test_blank_field_registry_entry_fails_closed() -> None:
    rule = CR("", "t", "w", frozenset({"research"}), ("e",), RuleKind.NAMING)
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, rules=(rule,), as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert any("blank or non-text" in note for note in assessment.intake_notes)


def test_malformed_tags_registry_entry_fails_closed() -> None:
    rule = CR("x", "t", "w", frozenset({""}), ("e",), RuleKind.NAMING)
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, rules=(rule,), as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert any("malformed tags" in note for note in assessment.intake_notes)


def test_malformed_evidence_registry_entry_fails_closed() -> None:
    rule = CR("x", "t", "w", frozenset({"research"}), ("",), RuleKind.NAMING)
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, rules=(rule,), as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert any(
        "malformed required evidence" in note for note in assessment.intake_notes
    )


def test_mixed_records_with_non_record_fail_closed() -> None:
    project = AffectedProject(
        description="p",
        tags=frozenset({"research"}),
        records=(ConsentRecord("a", "CONSENTED"), "junk"),  # type: ignore[list-item]
    )
    assessment = review_project(project, as_of=D)  # type: ignore[arg-type]
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert len(assessment.intake_dispositions) == len(project.records)
    assert assessment.history[0].party == "a"


def test_undigestable_registry_fails_closed() -> None:
    class BrokenRule(CR):
        def canonical(self):
            raise ValueError("cannot serialize this rule")

    rule = BrokenRule("x", "t", "w", frozenset({"research"}), ("e",), RuleKind.NAMING)
    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, rules=(rule,), as_of=D)
    assert assessment.status is LedgerStatus.UNACCOUNTED
    assert assessment.findings == ()
    assert assessment.registry_digest == ""
    assert any("could not be digested" in note for note in assessment.intake_notes)
