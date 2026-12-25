"""Review declared evidence; no verdict is consent or authority to act."""

from __future__ import annotations

from datetime import date

from .coverage import coverage_findings
from .declarations import project_diagnostics
from .enums import LedgerStatus, RuleKind, RuleStatus
from .history import history_findings, normalize
from .identity import NORMALIZATION, PROFILE, digest
from .intake import MAX_RECORDS, resolve_review_date, run_intake, text
from .obligations import OBLIGATIONS, rule_finding
from .records import (
    AffectedProject,
    ConsentRecord,
    ConsentRule,
    CoverageFinding,
    IntakeFinding,
    LedgerAssessment,
    RuleFinding,
)
from .registry import CONSENT_RULES, RULE_TAG_VOCABULARY
from .serialization import registry_digest
from .version import ASSESSMENT_SCHEMA, EVALUATOR_VERSION, __version__

_resolve_review_date = resolve_review_date


def _registry_shape_error(rules: tuple[ConsentRule, ...]) -> str | None:
    if not rules:
        return "empty registry cannot establish applicability"
    if len(rules) > MAX_RECORDS:
        return "registry exceeds supported limit"
    seen: set[str] = set()
    for index, rule in enumerate(rules):
        if not isinstance(rule, ConsentRule):
            return f"consent registry entry {index} is not a ConsentRule record"
        if not all(text(v) for v in (rule.id, rule.title, rule.wire)):
            return "blank or non-text registry fields"
        if rule.id in seen:
            return "duplicate id: " + rule.id
        seen.add(rule.id)
        if (
            not isinstance(rule.tags, frozenset)
            or not rule.tags
            or any(
                not isinstance(t, str) or t not in RULE_TAG_VOCABULARY
                for t in rule.tags
            )
        ):
            return "malformed tags"
        if (
            not isinstance(rule.required_evidence, tuple)
            or not rule.required_evidence
            or not all(text(v) for v in rule.required_evidence)
        ):
            return "malformed required evidence"
        if not isinstance(rule.kind, RuleKind):
            return "invalid kind"
        if (
            not isinstance(rule.obligation, str)
            or rule.obligation not in OBLIGATIONS
            or type(rule.require_provenance) is not bool
            or type(rule.conflict_sensitive) is not bool
        ):
            return "unsupported documentation predicate"
    return None


def review_project(
    project: AffectedProject,
    rules: tuple[ConsentRule, ...] = CONSENT_RULES,
    *,
    as_of: str | date | None = None,
) -> LedgerAssessment:
    """Apply the decision contract while retaining diagnostics and history.

    Existing recorded_on is capture date and default effective date. Missing
    provenance stays unknown. Invalid caller review dates raise explicitly.
    """
    review_date = _resolve_review_date(as_of)
    notes: list[str] = []
    registry_notes: list[str] = []
    kept: tuple[ConsentRecord, ...] = ()
    dispositions: tuple[IntakeFinding, ...] = ()
    history: tuple[ConsentRecord, ...] = ()
    coverage: tuple[CoverageFinding, ...] = ()
    declarations: tuple[str, ...] = ()
    boundary_failed = False
    malformed_project = not isinstance(project, AffectedProject)
    coverage_source: object = None
    records_source: object = None
    if malformed_project:
        notes.append("malformed project")
    else:
        coverage_source = project.coverage
        records_source = project.records
        try:
            kept, dispositions = run_intake(project.records, as_of=review_date)
        except ValueError as exc:
            boundary_failed = True
            notes.append("INPUT_BOUNDARY_FAILURE: " + str(exc))
        notes.extend(f"{f.code.value}: {f.detail}" for f in dispositions)
        if not kept and not boundary_failed:
            notes.append(
                "empty consent scan set"
                if not project.records
                else "every submitted record was set aside by intake"
            )
        history = normalize(kept)
        coverage = coverage_findings(project.coverage, history) + history_findings(
            history
        )
        coverage = tuple(sorted(coverage, key=lambda f: (f.code, f.party, f.detail)))
        declarations = project_diagnostics(project)
        notes.extend(declarations)
    if not isinstance(rules, tuple):
        registry_notes.append("registry must be an explicit tuple")
        rules = ()
    shape_error = _registry_shape_error(rules)
    reg_digest = ""
    if shape_error:
        registry_notes.append("consent registry is not safe to score: " + shape_error)
    else:
        try:
            reg_digest = registry_digest(rules)
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            registry_notes.append("consent registry could not be digested: " + str(exc))
    identity = tuple(
        sorted(
            {
                "schema_version": ASSESSMENT_SCHEMA,
                "evaluator_version": EVALUATOR_VERSION,
                "registry_version": __version__,
                "registry_digest": reg_digest,
                "review_date": review_date.isoformat(),
                "project_digest": digest(project),
                "coverage_manifest_digest": digest(coverage_source),
                "raw_submission_digest": digest(records_source),
                "normalized_history_digest": digest(history),
                "normalization_policy": NORMALIZATION,
                "canonicalization_profile": PROFILE,
            }.items()
        )
    )
    findings: tuple[RuleFinding, ...] = ()
    status = LedgerStatus.UNACCOUNTED
    if (
        not malformed_project
        and not registry_notes
        and not declarations
        and not boundary_failed
    ):
        applicable = tuple(
            sorted(
                (r for r in rules if r.tags & frozenset(project.tags)),
                key=lambda r: r.id,
            )
        )
        if not applicable:
            status = LedgerStatus.OUT_OF_SCOPE
            notes.append(
                "no rules applied to the declared tags; OUT_OF_SCOPE grants no clearance"
            )
        else:
            findings = tuple(
                rule_finding(r, project, history, coverage) for r in applicable
            )
            if all(f.status is RuleStatus.ACCOUNTED for f in findings):
                status = LedgerStatus.ACCOUNTED
    return LedgerAssessment(
        status,
        findings,
        tuple(notes + registry_notes),
        review_date.isoformat(),
        reg_digest,
        dispositions,
        tuple(registry_notes),
        coverage,
        tuple(notes),
        history,
        identity,
    )
