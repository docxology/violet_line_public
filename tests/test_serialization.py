"""Deterministic serialization and digesting."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest

from violet_line import (
    CONSENT_RULES,
    AffectedProject,
    assessment_digest,
    canonical_assessment,
    canonical_registry,
    registry_digest,
    review_project,
)
from violet_line.records import ConsentRule
from violet_line.enums import RuleKind


def test_registry_digest_is_sha256_hex() -> None:
    digest = registry_digest(CONSENT_RULES)
    assert len(digest) == 64
    int(digest, 16)  # parses as hex


def test_digest_order_insensitive() -> None:
    assert registry_digest(CONSENT_RULES) == registry_digest(
        tuple(reversed(CONSENT_RULES))
    )


def test_digest_changes_on_edit() -> None:
    edited = CONSENT_RULES[:-1] + (
        ConsentRule(
            "affected-parties-named-edited",
            "Changed",
            "w",
            frozenset({"research"}),
            ("x",),
            RuleKind.NAMING,
        ),
    )
    assert registry_digest(edited) != registry_digest(CONSENT_RULES)


def test_canonical_registry_is_sorted_json() -> None:
    text = canonical_registry(CONSENT_RULES)
    assert text == canonical_registry(tuple(reversed(CONSENT_RULES)))
    entries = json.loads(text)
    assert [entry["id"] for entry in entries] == sorted(
        rule.id for rule in CONSENT_RULES
    )


def test_assessment_digest_stable() -> None:
    from violet_line import AffectedProject, review_project
    from datetime import date

    project = AffectedProject(description="p", tags=frozenset({"research"}))
    a = review_project(project, as_of=date(2026, 8, 29))
    b = review_project(project, as_of=date(2026, 8, 29))
    assert assessment_digest(a) == assessment_digest(b)


def test_current_assessment_contract_identity() -> None:
    from violet_line import AffectedProject, canonical_assessment, review_project

    assessment = review_project(
        AffectedProject(description="synthetic", tags=frozenset({"research"})),
        as_of="2026-11-06",
    )
    payload = json.loads(canonical_assessment(assessment))
    assert payload["schema_version"] == "violet.assessment/3.0"
    assert payload["identity"]["schema_version"] == payload["schema_version"]
    assert payload["identity"]["evaluator_version"] == "violet.evaluator/3.0"


def test_canonical_registry_rejects_nonfinite_numbers() -> None:
    rule = ConsentRule(
        "nonfinite",
        "title",
        "wire",
        frozenset({"research"}),
        ("evidence",),
        RuleKind.NAMING,
        obligation=float("nan"),
    )
    with pytest.raises(ValueError):
        canonical_registry((rule,))


def test_canonical_assessment_rejects_nonfinite_numbers() -> None:
    assessment = review_project(
        AffectedProject("p", tags=frozenset({"research"})), as_of="2026-10-20"
    )
    bad = replace(assessment, intake_notes=(float("nan"),))
    with pytest.raises(ValueError):
        canonical_assessment(bad)
