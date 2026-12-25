"""Deterministic serialization and digesting for review and drift detection.

The digest is a review instrument: two reviewers holding the same digest are
talking about the same registry content, and an unexpected digest change is
a drift signal that the consent-rule set was edited. It carries no consent,
permission, or authorization semantics of any kind.
"""

from __future__ import annotations

import hashlib
import json

from .records import ConsentRule, LedgerAssessment
from .identity import wire
from .version import ASSESSMENT_SCHEMA


def canonical_registry(rules: tuple[ConsentRule, ...]) -> str:
    """Serialize rules into stable JSON for review and comparison."""

    payload = [rule.canonical() for rule in sorted(rules, key=lambda item: item.id)]
    return json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


def registry_digest(rules: tuple[ConsentRule, ...]) -> str:
    """Return a SHA-256 digest of the canonical registry serialization."""

    return hashlib.sha256(canonical_registry(rules).encode("utf-8")).hexdigest()


def canonical_assessment(assessment: LedgerAssessment) -> str:
    """Serialize an assessment into stable JSON so results can be archived.

    Two identical reviews of the same project produce byte-identical output,
    which lets an assessment be diffed and cited in a review record.
    """

    payload = {
        "schema_version": ASSESSMENT_SCHEMA,
        "status": assessment.status.value,
        "evaluated_as_of": assessment.evaluated_as_of,
        "registry_digest": assessment.registry_digest,
        "intake_notes": list(assessment.intake_notes),
        "identity": dict(assessment.identity),
        "intake_dispositions": wire(assessment.intake_dispositions),
        "registry_diagnostics": list(assessment.registry_diagnostics),
        "coverage_findings": wire(assessment.coverage_findings),
        "report_notes": list(assessment.report_notes),
        "history": wire(assessment.history),
        "findings": [
            {
                "rule_id": finding.rule_id,
                "status": finding.status.value,
                "reasons": list(finding.reasons),
                "evidence": list(finding.evidence),
                "unmet_obligations": list(finding.unmet_obligations),
            }
            for finding in assessment.findings
        ],
    }
    return json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


def assessment_digest(assessment: LedgerAssessment) -> str:
    """SHA-256 over the canonical assessment; the pointer an envelope carries."""

    return hashlib.sha256(canonical_assessment(assessment).encode("utf-8")).hexdigest()
