"""Public Violet Line API.

The Violet Line answers one question: *who else is affected, and have they
agreed?* It maintains a consent ledger of affected parties per project,
where absence of consent is recorded, never inferred. It must never become
a proxy for anyone's consent or a permission-scraping mechanism: a ledger
entry is a record of what someone said at a review date, not permission.
"""

from __future__ import annotations

from .enums import (
    ConsentState,
    IntakeCode,
    LedgerStatus,
    RuleKind,
    RuleStatus,
)
from .envelope import (
    ENVELOPE_SCHEMA,
    SCOPE_AND_NONCLAIMS,
    VIOLET_LINE_ID,
    LedgerEnvelope,
    envelope_matches_assessment,
    ledger_envelope,
)
from .evaluator import review_project
from .intake import ACCEPTED_STATES, run_intake
from .invariants import (
    RegistryCheck,
    all_invariants,
    check_evidence_labels_matchable,
    check_kind_coverage,
    check_registry_digest_computable,
    check_rule_fields_populated,
    check_rule_ids_distinct,
    check_rule_kind_valid,
    check_rule_tags_reachable,
    invariants_hold,
)
from .records import (
    CoverageManifest,
    CoverageParty,
    CoverageFinding,
    Documentation,
    EvidenceReference,
    UseDeclaration,
    AffectedProject,
    ConsentRecord,
    ConsentRule,
    IntakeFinding,
    LedgerAssessment,
    RuleFinding,
)
from .registry import CONSENT_RULES, RULE_TAG_VOCABULARY, registry_ids
from .serialization import (
    assessment_digest,
    canonical_assessment,
    canonical_registry,
    registry_digest,
)
from .version import __version__
from .submission import review_json, review_file
from .privacy import RestrictedEvidence, public_scope_export

LINE_SET_BINDING = {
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

__all__ = [
    "CoverageManifest",
    "CoverageParty",
    "CoverageFinding",
    "Documentation",
    "EvidenceReference",
    "UseDeclaration",
    "RestrictedEvidence",
    "public_scope_export",
    "review_json",
    "review_file",
    "ACCEPTED_STATES",
    "AffectedProject",
    "ConsentRecord",
    "ConsentRule",
    "ConsentState",
    "CONSENT_RULES",
    "ENVELOPE_SCHEMA",
    "IntakeCode",
    "IntakeFinding",
    "LedgerAssessment",
    "LedgerEnvelope",
    "LedgerStatus",
    "LINE_SET_BINDING",
    "RegistryCheck",
    "RULE_TAG_VOCABULARY",
    "RuleFinding",
    "RuleKind",
    "RuleStatus",
    "SCOPE_AND_NONCLAIMS",
    "VIOLET_LINE_ID",
    "__version__",
    "all_invariants",
    "assessment_digest",
    "canonical_assessment",
    "canonical_registry",
    "check_evidence_labels_matchable",
    "check_kind_coverage",
    "check_registry_digest_computable",
    "check_rule_fields_populated",
    "check_rule_ids_distinct",
    "check_rule_kind_valid",
    "check_rule_tags_reachable",
    "envelope_matches_assessment",
    "invariants_hold",
    "ledger_envelope",
    "registry_digest",
    "registry_ids",
    "review_project",
    "run_intake",
]
