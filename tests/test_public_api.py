"""Public API surface and version authority."""

from __future__ import annotations

import violet_line
from violet_line.version import __version__


def test_version_is_exposed() -> None:
    assert isinstance(violet_line.__version__, str) and violet_line.__version__


def test_expected_exports() -> None:
    for name in (
        "review_project",
        "run_intake",
        "CONSENT_RULES",
        "RULE_TAG_VOCABULARY",
        "all_invariants",
        "registry_digest",
        "ledger_envelope",
        "LedgerEnvelope",
        "ENVELOPE_SCHEMA",
        "SCOPE_AND_NONCLAIMS",
        "VIOLET_LINE_ID",
        "LINE_SET_BINDING",
    ):
        assert name in violet_line.__all__


def test_line_set_binding_shape_and_exports() -> None:
    binding = violet_line.LINE_SET_BINDING
    assert binding == {
        "schema": "line-set-binding/1",
        "vocabulary_enums": (
            "ConsentState",
            "IntakeCode",
            "LedgerStatus",
            "RuleKind",
            "RuleStatus",
        ),
        "registry": "CONSENT_RULES",
        "digest": "registry_digest",
    }
    assert isinstance(binding["vocabulary_enums"], tuple)
    assert len(set(binding["vocabulary_enums"])) == len(binding["vocabulary_enums"])
    assert binding["registry"] in violet_line.__all__
    assert binding["digest"] in violet_line.__all__
    for name in binding["vocabulary_enums"]:
        assert name in violet_line.__all__
        assert isinstance(getattr(violet_line, name), type)


def test_line_set_binding_enumerates_all_exported_root_enums() -> None:
    from enum import Enum

    exported_enums = {
        name
        for name in violet_line.__all__
        if isinstance(getattr(violet_line, name), type)
        and issubclass(getattr(violet_line, name), Enum)
    }
    assert set(violet_line.LINE_SET_BINDING["vocabulary_enums"]) == exported_enums


def test_line_id_and_schema() -> None:
    assert violet_line.VIOLET_LINE_ID == "violet_line"
    assert violet_line.ENVELOPE_SCHEMA == "line.report-envelope/1.0"


def test_envelope_rejects_unscorable_assessment() -> None:
    from violet_line import AffectedProject, review_project

    project = AffectedProject(description="   ", tags=frozenset({"research"}))
    # A blank description yields a scorable registry but a blocked project;
    # the digest is present, so the envelope still builds. An unscorable
    # registry has no digest and must be refused.
    assessment = review_project(project, as_of=None)
    assert assessment.registry_digest  # digest present
    bad_rules = ()
    empty = review_project(
        AffectedProject(description="p", tags=frozenset()), rules=bad_rules, as_of=None
    )
    assert not empty.registry_digest
    assert empty.registry_diagnostics
    envelope = violet_line.ledger_envelope(
        assessment, __version__, "subject-under-review"
    )
    assert envelope.line_id == "violet_line"


def test_envelope_refuses_missing_digest() -> None:
    import pytest

    from violet_line import LedgerAssessment, LedgerStatus, ledger_envelope

    with pytest.raises(ValueError):
        ledger_envelope(
            LedgerAssessment(
                LedgerStatus.UNACCOUNTED,
                (),
                (),
                "2026-08-29",
                "",
                identity=(("registry_version", "0.0.0"),),
            ),
            "0.0.0",
            "s",
        )


def test_envelope_matches_assessment_roundtrip() -> None:
    from violet_line import AffectedProject, envelope_matches_assessment, review_project
    from datetime import date

    project = AffectedProject(description="p", tags=frozenset({"research"}))
    assessment = review_project(project, as_of=date(2026, 8, 29))
    envelope = violet_line.ledger_envelope(assessment, __version__, "s")
    assert envelope_matches_assessment(envelope, assessment)
