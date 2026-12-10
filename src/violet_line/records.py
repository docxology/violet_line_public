"""Frozen record types for consent rules, projects, and assessments."""

from __future__ import annotations

from dataclasses import dataclass

from .enums import IntakeCode, LedgerStatus, RuleKind, RuleStatus


@dataclass(frozen=True)
class ConsentRule:
    """A wire of the Violet Line: what a consent ledger must do, and the
    evidence labels a reviewer could inspect.

    ``kind`` groups the rule into a family so registry balance can be
    reviewed. ``required_evidence`` names the ledger records a reviewer
    should be able to find when the rule applies.
    """

    id: str
    title: str
    wire: str
    tags: frozenset[str]
    required_evidence: tuple[str, ...]
    kind: RuleKind
    obligation: str = "recording"
    require_provenance: bool = False
    conflict_sensitive: bool = False

    def canonical(self) -> dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "wire": self.wire,
            "tags": sorted(self.tags),
            "required_evidence": list(self.required_evidence),
            "kind": self.kind.value,
            "obligation": self.obligation,
            "require_provenance": self.require_provenance,
            "conflict_sensitive": self.conflict_sensitive,
        }


@dataclass(frozen=True)
class ConsentRecord:
    """One party's recorded consent state, as submitted for intake.

    ``state`` is the recorded state's raw value; intake normalizes it. An
    UNRECORDED state explicitly records missing evidence, never that no consent was given —
    absence recorded, never inferred. A missing or malformed record is not
    an UNRECORDED state; intake sets it aside instead.
    """

    party: str
    state: str
    scope: str | None = None
    recorded_on: str | None = None
    statement_id: str = ""
    effective_on: str | None = None
    supersedes: tuple[str, ...] = ()
    material_id: str = ""
    descriptors: tuple[tuple[str, str], ...] = ()
    provenance: EvidenceReference | None = None


@dataclass(frozen=True)
class EvidenceReference:
    reference: str
    recorder: str
    captured_on: str
    authority: str = "unverified-third-party"
    verification: str = "unverified"
    available: bool = True


@dataclass(frozen=True)
class CoverageParty:
    party: str
    identification_source: str
    unit: str = "individual"
    members: tuple[str, ...] = ()


@dataclass(frozen=True)
class CoverageManifest:
    parties: tuple[CoverageParty, ...]
    boundary: str
    limitations: tuple[str, ...]
    previous_digest: str = ""
    change_note: str = ""


@dataclass(frozen=True)
class UseDeclaration:
    """A current-as-reviewed use, not a dated declaration of historical use."""

    party: str
    statement_id: str
    material_id: str
    scope: str
    descriptors: tuple[tuple[str, str], ...] = ()
    destination: str = ""
    scope_reference: str = ""


@dataclass(frozen=True)
class Documentation:
    party: str
    label: str
    reference: str
    available: bool = True


@dataclass(frozen=True)
class CoverageFinding:
    code: str
    party: str
    detail: str


@dataclass(frozen=True)
class IntakeFinding:
    """One submitted record's staged-intake disposition."""

    code: IntakeCode
    party: str
    detail: str


@dataclass(frozen=True)
class AffectedProject:
    """A project reviewed against the consent ledger.

    ``records`` is the raw submission; intake stages it before scoring.
    ``tags`` declare which rule families apply.
    """

    description: str
    records: tuple[ConsentRecord, ...] = ()
    tags: frozenset[str] = frozenset()
    coverage: CoverageManifest | None = None
    uses: tuple[UseDeclaration, ...] = ()
    documentation: tuple[Documentation, ...] = ()
    schema_version: str = "violet.submission/2.0"


@dataclass(frozen=True)
class RuleFinding:
    """One rule-level outcome with a reviewable reason trail."""

    rule_id: str
    status: RuleStatus
    reasons: tuple[str, ...]
    evidence: tuple[str, ...] = ()
    unmet_obligations: tuple[str, ...] = ()


@dataclass(frozen=True)
class LedgerAssessment:
    """A complete consent-ledger assessment."""

    status: LedgerStatus
    findings: tuple[RuleFinding, ...]
    intake_notes: tuple[str, ...] = ()
    evaluated_as_of: str = ""
    registry_digest: str = ""
    intake_dispositions: tuple[IntakeFinding, ...] = ()
    registry_diagnostics: tuple[str, ...] = ()
    coverage_findings: tuple[CoverageFinding, ...] = ()
    report_notes: tuple[str, ...] = ()
    history: tuple[ConsentRecord, ...] = ()
    identity: tuple[tuple[str, str], ...] = ()
