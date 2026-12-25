"""Invariant battery: green on the real registry, red on planted-bad ones."""

from __future__ import annotations

from violet_line import (
    CONSENT_RULES,
    all_invariants,
    invariants_hold,
)
from violet_line.enums import RuleKind
from violet_line.records import ConsentRule


def _rule(**overrides) -> ConsentRule:
    kwargs = dict(
        id="r",
        title="t",
        wire="w",
        tags=frozenset({"research"}),
        required_evidence=("e",),
        kind=RuleKind.NAMING,
    )
    kwargs.update(overrides)
    return ConsentRule(**kwargs)


def test_battery_green_on_real_registry() -> None:
    checks = all_invariants(CONSENT_RULES)
    assert all(check.passed for check in checks)
    assert invariants_hold()


def test_duplicate_id_detected() -> None:
    assert not invariants_hold((_rule(), _rule()))


def test_blank_field_detected() -> None:
    assert not invariants_hold(
        (
            _rule(
                wire="  ",
            ),
        )
    )


def test_unknown_tag_detected() -> None:
    assert not invariants_hold((_rule(tags=frozenset({"crypto"})),))


def test_empty_tags_detected() -> None:
    assert not invariants_hold((_rule(tags=frozenset()),))


def test_bad_kind_detected() -> None:
    bad = (_rule(kind="care"),)
    checks = all_invariants(bad)  # type: ignore[arg-type]
    by_name = {check.name: check for check in checks}
    assert not by_name["rule_kind_valid"].passed


def test_kind_coverage_gap_detected() -> None:
    single_family = tuple(_rule(id=f"r{i}", kind=RuleKind.NAMING) for i in range(6))
    assert not invariants_hold(single_family)


def test_malformed_evidence_detected() -> None:
    assert not invariants_hold((_rule(required_evidence=("E",)),))
    assert not invariants_hold((_rule(required_evidence=("a", "a")),))


def test_digest_check_fails_on_unserializable() -> None:
    class NotARule:
        pass

    checks = all_invariants((NotARule(),))  # type: ignore[list-item]
    by_name = {check.name: check for check in checks}
    assert not by_name["registry_digest_computable"].passed
