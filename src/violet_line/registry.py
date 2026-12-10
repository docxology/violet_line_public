"""The versioned Violet Line consent-rule registry.

Every entry names one thing a consent ledger must do for a project's
affected parties, the tags that make it applicable, and the ledger records
a reviewer could inspect. The registry is a method instrument: it describes
how consent of affected parties is recorded and honored, and never grants,
implies, or scrapes permission for anything.
"""

from __future__ import annotations

from dataclasses import replace

from .enums import RuleKind
from .records import ConsentRule

#: The reviewed tag vocabulary. Rule tags outside this set are unreviewable
#: drift; the invariants battery enforces membership.
RULE_TAG_VOCABULARY: frozenset[str] = frozenset(
    {"software", "research", "writing", "community", "data"}
)

_DECLARED_RULES: tuple[ConsentRule, ...] = (
    ConsentRule(
        "affected-parties-named",
        "Name the affected parties before the work starts",
        "List the people, groups, and communities the project can reach, "
        "including those who would never see the output unaided.",
        frozenset({"software", "research", "writing", "community", "data"}),
        ("party_roster",),
        RuleKind.NAMING,
    ),
    ConsentRule(
        "ask-before-include",
        "Ask before including someone's data, words, or name",
        "Seek a recordable answer before a person's material enters the "
        "project, and record the answer whatever it is.",
        frozenset({"research", "writing", "data"}),
        ("consent_record", "scope_note"),
        RuleKind.RECORDING,
    ),
    ConsentRule(
        "decline-recorded",
        "Record a decline as a decline",
        "When a party says no, record the refusal in the ledger rather than "
        "marking them as unreachable or silent.",
        frozenset({"research", "data", "community"}),
        ("decline_entry",),
        RuleKind.HONORING,
    ),
    ConsentRule(
        "withdrawal-honored",
        "Honor a withdrawal promptly",
        "When consent is withdrawn, remove or clearly fence the withdrawn "
        "party's material and record the withdrawal date.",
        frozenset({"data", "software"}),
        ("withdrawal_entry", "removal_note"),
        RuleKind.HONORING,
    ),
    ConsentRule(
        "scope-matched",
        "Match use to the scope consent was given for",
        "Use each party's material only inside the scope their consent "
        "named; a wider use needs a fresh consent record.",
        frozenset({"research", "data", "software"}),
        ("scope_note", "use_log"),
        RuleKind.BOUNDING,
    ),
    ConsentRule(
        "absence-never-inferred",
        "Treat an absent answer as absent",
        "Where no consent record exists, record UNRECORDED in the ledger; "
        "silence is never read as consent or as refusal.",
        frozenset({"research", "data", "writing", "community", "software"}),
        ("unrecorded_entry",),
        RuleKind.RECORDING,
    ),
    ConsentRule(
        "intermediaries-checked",
        "Check consent of intermediaries and bystanders",
        "Name intermediaries whose quotes, messages, or spaces the project "
        "passes through, and treat them as affected parties in their own right.",
        frozenset({"community", "writing"}),
        ("party_roster", "intermediary_note"),
        RuleKind.NAMING,
    ),
    ConsentRule(
        "downstream-visible",
        "Make consent visible downstream",
        "Carry the consent scope with the material wherever it travels, so "
        "a downstream user meets the same boundary the party set.",
        frozenset({"software", "data"}),
        ("use_log", "downstream_note"),
        RuleKind.BOUNDING,
    ),
)


_OBLIGATIONS = {
    "affected-parties-named": "coverage",
    "ask-before-include": "recording_scope",
    "decline-recorded": "recording",
    "withdrawal-honored": "withdrawal",
    "scope-matched": "scope",
    "absence-never-inferred": "recording",
    "intermediaries-checked": "intermediaries",
    "downstream-visible": "downstream",
}
CONSENT_RULES = tuple(
    replace(rule, obligation=_OBLIGATIONS[rule.id], conflict_sensitive=True)
    for rule in _DECLARED_RULES
)


def registry_ids() -> tuple[str, ...]:
    """Return registry ids in declaration order."""

    return tuple(rule.id for rule in CONSENT_RULES)
