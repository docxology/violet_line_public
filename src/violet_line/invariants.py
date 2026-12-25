"""Structural review checks over the Violet Line consent-rule registry.

Pure-compute checks (zero I/O) that validate the *shape* of the registry
rather than any single project review. Each ``check_*`` returns one
:class:`RegistryCheck`; ``all_invariants`` runs the full battery. The test
suite asserts every check passes on the real registry AND fails on a
planted-bad registry (proof-of-detection) — a green check that never saw a
bad input does not count.
"""

from __future__ import annotations

from dataclasses import dataclass

from .enums import RuleKind
from .intake import text as intake_text
from .obligations import OBLIGATIONS
from .records import ConsentRule
from .registry import CONSENT_RULES, RULE_TAG_VOCABULARY
from .serialization import registry_digest


@dataclass(frozen=True)
class RegistryCheck:
    """One structural check outcome."""

    name: str
    passed: bool
    detail: str


def _text(value: object) -> bool:
    """True when ``value`` is a non-blank string."""

    return isinstance(value, str) and bool(value.strip())


def check_rule_ids_distinct(rules: tuple[ConsentRule, ...]) -> RegistryCheck:
    """Every rule id is a distinct, non-blank string.

    A duplicate id makes findings ambiguous; a blank id makes the reasons
    trail unreadable.
    """

    blank: list[str] = []
    countable: list[str] = []
    for rule in rules:
        if not isinstance(rule, ConsentRule):
            blank.append(repr(rule))
            continue
        identifier = getattr(rule, "id", None)
        if not isinstance(identifier, str) or not identifier.strip():
            blank.append(repr(identifier))
            continue
        countable.append(identifier)
    counts: dict[str, int] = {}
    for identifier in countable:
        counts[identifier] = counts.get(identifier, 0) + 1
    dupes = sorted(identifier for identifier, count in counts.items() if count > 1)
    ok = bool(rules) and not dupes and not blank
    detail = "ok" if ok else f"duplicate ids: {dupes}; unusable ids: {blank}"
    return RegistryCheck("rule_ids_distinct", ok, detail)


def check_rule_fields_populated(rules: tuple[ConsentRule, ...]) -> RegistryCheck:
    """Rule text and required-evidence records must have the declared shape.

    An empty wire or evidence list turns a rule into an unreviewable slogan
    — it could never fail, which is drift the evaluator cannot see.
    """

    bad: list[str] = []
    for rule in rules:
        if not isinstance(rule, ConsentRule):
            bad.append(f"{repr(rule)}:not a ConsentRule record")
            continue
        identifier = repr(getattr(rule, "id", "<missing id>"))
        if not all(
            intake_text(getattr(rule, field, None)) for field in ("id", "title", "wire")
        ):
            bad.append(f"{identifier}:blank or out-of-bounds rule text")
        evidence = getattr(rule, "required_evidence", None)
        if (
            not isinstance(evidence, tuple)
            or not evidence
            or any(not intake_text(label) for label in evidence)
        ):
            bad.append(f"{identifier}:missing, malformed, or blank required evidence")
        obligation = getattr(rule, "obligation", None)
        if not isinstance(obligation, str) or obligation not in OBLIGATIONS:
            bad.append(f"{identifier}:invalid obligation {obligation!r}")
        if type(getattr(rule, "require_provenance", None)) is not bool:
            bad.append(f"{identifier}:require_provenance must be bool")
        if type(getattr(rule, "conflict_sensitive", None)) is not bool:
            bad.append(f"{identifier}:conflict_sensitive must be bool")
    ok = bool(rules) and not bad
    return RegistryCheck(
        "rule_fields_populated", ok, "ok" if ok else f"unpopulated: {bad}"
    )


def check_rule_tags_reachable(rules: tuple[ConsentRule, ...]) -> RegistryCheck:
    """Every rule has at least one tag from the reviewed vocabulary.

    A zero-tag rule can never intersect a project, so it silently drops out
    of every review; an out-of-vocabulary tag is unreviewed drift.
    """

    unreachable: list[str] = []
    unknown: list[str] = []
    for rule in rules:
        if not isinstance(rule, ConsentRule):
            unreachable.append(repr(rule))
            continue
        rule_id = getattr(rule, "id", "<missing id>")
        tags = getattr(rule, "tags", None)
        if not isinstance(tags, frozenset) or not tags:
            unreachable.append(repr(rule_id))
            continue
        for tag in tags:
            if not isinstance(tag, str) or tag not in RULE_TAG_VOCABULARY:
                unknown.append(f"{rule_id!r}:{tag!r}")
    unreachable.sort()
    unknown.sort()
    ok = bool(rules) and not unreachable and not unknown
    detail = (
        "ok" if ok else f"unreachable rules: {unreachable}; unknown tags: {unknown}"
    )
    return RegistryCheck("rule_tags_reachable", ok, detail)


def check_rule_kind_valid(rules: tuple[ConsentRule, ...]) -> RegistryCheck:
    """Every kind must be a real RuleKind member.

    ``dataclasses.replace(rule, kind="care")`` succeeds silently; a string
    kind would then break canonical serialization and family review.
    """

    bad = [
        getattr(rule, "id", repr(rule))
        for rule in rules
        if not isinstance(rule, ConsentRule) or not isinstance(rule.kind, RuleKind)
    ]
    ok = bool(rules) and not bad
    return RegistryCheck(
        "rule_kind_valid", ok, "ok" if ok else f"invalid kind on: {bad}"
    )


def check_kind_coverage(rules: tuple[ConsentRule, ...]) -> RegistryCheck:
    """Every rule family retains at least one rule.

    Losing a whole family (for example, all HONORING entries) would quietly
    narrow what the Violet Line can ever ask of a consent ledger.
    """

    covered = {
        rule.kind
        for rule in rules
        if isinstance(rule, ConsentRule) and isinstance(rule.kind, RuleKind)
    }
    missing = sorted(kind.value for kind in RuleKind if kind not in covered)
    ok = not missing
    return RegistryCheck(
        "kind_coverage", ok, "ok" if ok else f"families without a rule: {missing}"
    )


def check_evidence_labels_matchable(rules: tuple[ConsentRule, ...]) -> RegistryCheck:
    """Required evidence labels are distinct per rule and match-normalized.

    A duplicate label double-counts one observation; a label that differs
    from its own match-normalized form could never be satisfied consistently.
    """

    bad: list[str] = []
    for rule in rules:
        if not isinstance(rule, ConsentRule):
            bad.append(f"{repr(rule)}:not a ConsentRule record")
            continue
        labels = getattr(rule, "required_evidence", None)
        rule_id = getattr(rule, "id", "<missing id>")
        if not isinstance(labels, tuple):
            bad.append(f"{rule_id}:evidence must be a tuple")
            continue
        dupes = sorted({repr(label) for label in labels if labels.count(label) > 1})
        if dupes:
            bad.append(f"{rule_id}:duplicate {dupes}")
        unmatchable: list[str] = []
        malformed: list[str] = []
        for label in labels:
            if not isinstance(label, str):
                malformed.append(repr(label))
            elif label != label.strip().lower():
                unmatchable.append(label)
        if malformed:
            bad.append(f"{rule_id}:non-text {sorted(malformed)}")
        if unmatchable:
            bad.append(f"{rule_id}:unmatchable {sorted(unmatchable)}")
    ok = bool(rules) and not bad
    return RegistryCheck(
        "evidence_labels_matchable", ok, "ok" if ok else f"labels: {bad}"
    )


def check_registry_digest_computable(rules: tuple[ConsentRule, ...]) -> RegistryCheck:
    """Canonical serialization and digesting must succeed on the registry.

    A registry that cannot be digested cannot be reviewed for drift at all,
    so a serialization break is itself a structural failure.
    """

    if not rules:
        return RegistryCheck("registry_digest_computable", False, "empty registry")
    try:
        registry_digest(tuple(rules))
    except (AttributeError, TypeError, ValueError) as exc:
        return RegistryCheck(
            "registry_digest_computable", False, f"digest failed: {exc}"
        )
    return RegistryCheck("registry_digest_computable", True, "ok")


def all_invariants(
    rules: tuple[ConsentRule, ...] = CONSENT_RULES,
) -> tuple[RegistryCheck, ...]:
    """Run every structural check and return the results in battery order."""

    return (
        check_rule_ids_distinct(rules),
        check_rule_fields_populated(rules),
        check_rule_tags_reachable(rules),
        check_rule_kind_valid(rules),
        check_kind_coverage(rules),
        check_evidence_labels_matchable(rules),
        check_registry_digest_computable(rules),
    )


def invariants_hold(rules: tuple[ConsentRule, ...] = CONSENT_RULES) -> bool:
    """True iff every structural check passes on ``rules``."""

    return all(check.passed for check in all_invariants(rules))
