"""Registry content and shape."""

from __future__ import annotations

from violet_line import (
    CONSENT_RULES,
    RULE_TAG_VOCABULARY,
    RuleKind,
    registry_ids,
)


def test_registry_has_at_least_six_rules() -> None:
    assert len(CONSENT_RULES) >= 6


def test_registry_ids_distinct() -> None:
    ids = registry_ids()
    assert len(ids) == len(set(ids))


def test_every_family_covered() -> None:
    kinds = {rule.kind for rule in CONSENT_RULES}
    assert kinds == set(RuleKind)


def test_tags_within_vocabulary() -> None:
    for rule in CONSENT_RULES:
        assert rule.tags <= RULE_TAG_VOCABULARY
        assert rule.tags


def test_vocabulary_nonempty() -> None:
    assert len(RULE_TAG_VOCABULARY) >= 4


def test_canonical_form_sorted_and_typed() -> None:
    canonical = [rule.canonical() for rule in CONSENT_RULES]
    for entry in canonical:
        assert entry["tags"] == sorted(entry["tags"])  # type: ignore[union-attr]
        assert isinstance(entry["kind"], str)  # type: ignore[union-attr]


def test_current_native_vocabulary_has_no_retired_identities() -> None:
    assert RuleKind.HONORING.value == "HONORING"
    assert "HONOURING" not in RuleKind.__members__
    ids = registry_ids()
    assert "withdrawal-honored" in ids
    assert "withdrawal-honoured" not in ids
    canonical = {rule.id: rule.canonical() for rule in CONSENT_RULES}
    assert canonical["withdrawal-honored"]["kind"] == RuleKind.HONORING.value
    assert canonical["withdrawal-honored"]["obligation"] == "withdrawal"
    assert {entry["kind"] for entry in canonical.values()} == {
        kind.value for kind in RuleKind
    }
