"""Documentation predicates inspect declared evidence, never permission to act."""

from __future__ import annotations

from .records import (
    AffectedProject,
    ConsentRecord,
    ConsentRule,
    CoverageFinding,
    RuleFinding,
)
from .enums import RuleStatus
from .intake import text
from .history import valid_supersession

OBLIGATIONS = frozenset(
    {
        "recording",
        "coverage",
        "recording_scope",
        "withdrawal",
        "scope",
        "intermediaries",
        "downstream",
    }
)


def scope_gaps(
    project: AffectedProject, history: tuple[ConsentRecord, ...]
) -> tuple[str, ...]:
    gaps: set[str] = set()
    if not project.uses:
        gaps.add("USE_DECLARATION_MISSING")
    for use in project.uses:
        use_party = use.party.strip()
        statement_matches = [
            r
            for r in history
            if use.statement_id and r.statement_id == use.statement_id
        ]
        if len(statement_matches) != 1:
            gaps.add("SCOPE_EVIDENCE_MISSING:" + use_party)
            continue
        record = statement_matches[0]
        if record.party != use_party or record.material_id != use.material_id:
            gaps.add("SCOPE_EVIDENCE_MISSING:" + use_party)
            continue
        if (
            record.state != "CONSENTED"
            or not record.scope
            or record.scope != use.scope
            or not record.descriptors
            or tuple(sorted(use.descriptors)) != record.descriptors
            or not record.recorded_on
            or record.provenance is None
            or not record.provenance.available
            or record.provenance.verification != "verified"
            or record.provenance.authority == "unverified-third-party"
        ):
            gaps.add("FRESH_SCOPE_DOCUMENTATION_REQUIRED:" + use_party)
        for other in history:
            if other.party != record.party:
                continue
            if other.material_id not in (record.material_id, ""):
                continue
            if record.statement_id in other.supersedes and valid_supersession(
                record, other
            ):
                gaps.add("SUPERSEDED_SCOPE_DOCUMENTATION:" + use_party)
            if other.state in ("DECLINED", "WITHDRAWN"):
                superseded = bool(
                    other.statement_id
                    and other.statement_id in record.supersedes
                    and valid_supersession(other, record)
                )
                if not superseded:
                    gaps.add("REFUSAL_OR_WITHDRAWAL_REQUIRES_REVIEW:" + use_party)
    return tuple(sorted(gaps))


def rule_finding(
    rule: ConsentRule,
    project: AffectedProject,
    history: tuple[ConsentRecord, ...],
    coverage: tuple[CoverageFinding, ...],
) -> RuleFinding:
    gaps: set[str] = set()
    if not history:
        gaps.add("no consent records were kept by intake")
    for r in history:
        if r.state == "UNRECORDED":
            gaps.add("UNRECORDED:" + r.party)
        if rule.require_provenance and (
            r.provenance is None
            or not r.provenance.available
            or r.provenance.verification != "verified"
            or r.provenance.authority == "unverified-third-party"
        ):
            gaps.add("PROVENANCE_UNVERIFIED:" + r.party)
    for finding in coverage:
        if finding.code in {
            "MISSING_PARTY_RECORD",
            "MALFORMED_MANIFEST",
            "DUPLICATE_MANIFEST_PARTY",
            "UNENUMERATED_COHORT",
            "REPRESENTATION_UNRESOLVED",
        }:
            gaps.add(finding.code + ":" + finding.party)
        if (
            rule.conflict_sensitive or rule.obligation in {"scope", "downstream"}
        ) and finding.code in {
            "UNRESOLVED_CONFLICT",
            "DUPLICATE_STATEMENT_ID",
            "UNRESOLVED_SUPERSESSION",
        }:
            gaps.add(finding.code + ":" + finding.party)
    if rule.obligation == "coverage" and project.coverage is None:
        gaps.add("COVERAGE_UNDECLARED")
    if rule.obligation == "recording_scope":
        gaps.update("SCOPE_NOTE_MISSING:" + r.party for r in history if not r.scope)
    if rule.obligation in {"scope", "downstream"}:
        gaps.update(scope_gaps(project, history))
    if rule.obligation == "downstream":
        gaps.update(
            "DOWNSTREAM_NOTICE_MISSING:" + u.party.strip()
            for u in project.uses
            if not text(u.destination) or not text(u.scope_reference)
        )
    required_docs = set()
    if rule.obligation == "withdrawal":
        required_docs = {
            (r.party, "removal_note") for r in history if r.state == "WITHDRAWN"
        }
        gaps.update(
            "WITHDRAWAL_DATE_MISSING:" + r.party
            for r in history
            if r.state == "WITHDRAWN" and not r.recorded_on
        )
    if rule.obligation == "intermediaries":
        required_docs = {(r.party, "intermediary_note") for r in history}
    available = {
        (d.party.strip(), d.label)
        for d in project.documentation
        if d.available and d.reference
    }
    gaps.update(
        "DOCUMENTATION_MISSING:" + party + ":" + label
        for party, label in required_docs - available
    )
    evidence = tuple(sorted({r.statement_id or r.party for r in history}))
    unmet = tuple(sorted(gaps))
    return RuleFinding(
        rule.id,
        RuleStatus.UNACCOUNTED if unmet else RuleStatus.ACCOUNTED,
        unmet
        or (
            "recorded evidence satisfies this documentation predicate; no authority to act",
        ),
        evidence,
        unmet,
    )
