"""Review declared evidence; no verdict is consent or authority to act."""

from __future__ import annotations

from datetime import date, datetime

from .coverage import coverage_findings
from .declarations import project_diagnostics
from .enums import LedgerStatus, RuleKind, RuleStatus
from .history import history_findings, normalize
from .identity import NORMALIZATION, PROFILE, digest
from .intake import MAX_RECORDS, calendar_date, run_intake, text
from .obligations import OBLIGATIONS, rule_finding
from .records import AffectedProject, ConsentRule, LedgerAssessment
from .registry import CONSENT_RULES, RULE_TAG_VOCABULARY
from .serialization import registry_digest
from .version import ASSESSMENT_SCHEMA, EVALUATOR_VERSION, __version__


def _resolve_review_date(as_of: str | date | None) -> date:
    if as_of is None:
        return date.today()
    if isinstance(as_of, str):
        return calendar_date(as_of)
    if isinstance(as_of, date) and not isinstance(as_of, datetime):
        return as_of
    raise TypeError("as_of must be None, YYYY-MM-DD, or datetime.date without time")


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
    kept, dispositions = (), ()
    if not isinstance(project, AffectedProject):
        return LedgerAssessment(
            LedgerStatus.UNACCOUNTED,
            (),
            evaluated_as_of=review_date.isoformat(),
            report_notes=("malformed project",),
        )
    try:
        kept, dispositions = run_intake(project.records, as_of=review_date)
    except ValueError as exc:
        notes.append("INPUT_BOUNDARY_FAILURE: " + str(exc))
    notes.extend(f"{f.code.value}: {f.detail}" for f in dispositions)
    if not kept:
        notes.append(
            "empty consent scan set"
            if not project.records
            else "every submitted record was set aside by intake"
        )
    history = normalize(kept)
    coverage = coverage_findings(project.coverage, history) + history_findings(history)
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
                "coverage_manifest_digest": digest(project.coverage),
                "raw_submission_digest": digest(project.records),
                "normalized_history_digest": digest(history),
                "normalization_policy": NORMALIZATION,
                "canonicalization_profile": PROFILE,
            }.items()
        )
    )
    findings = ()
    status = LedgerStatus.UNACCOUNTED
    boundary_failed = any(note.startswith("INPUT_BOUNDARY_FAILURE") for note in notes)
    if not registry_notes and not declarations and not boundary_failed:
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
