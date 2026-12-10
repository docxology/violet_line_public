"""Every numeric claim in data/claim_ledger.yaml is re-derived from the package.

Refuses a row with no derivation and a derivation with no row: the ledger is
checked, not merely declared. No number here is hardcoded in the package;
each is computed live and compared.
"""

from __future__ import annotations

import re
from pathlib import Path

from violet_line import (
    CONSENT_RULES,
    RULE_TAG_VOCABULARY,
    RuleKind,
    all_invariants,
    registry_digest,
)
from violet_line.figures import FIGURE_PLATES

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data" / "claim_ledger.yaml"


_ROW = re.compile(
    r"claim_id: ([a-z0-9-]+), kind: number, value: ([0-9]+)"
)


def _rows() -> dict[str, int]:
    """Parse the flat ledger rows with a regex; the ledger is line-shaped.

    Runtime stays pure standard library, so a YAML dependency is not
    available here and not needed for this ledger's one-line row format.
    """

    matches = _ROW.findall(LEDGER.read_text(encoding="utf-8"))
    return {claim_id: int(value) for claim_id, value in matches}


def _derived() -> dict[str, int]:
    rules = CONSENT_RULES
    tag_reach: dict[str, int] = {}
    tag_burden: dict[str, int] = {}
    for tag in sorted(RULE_TAG_VOCABULARY):
        applicable = [rule for rule in rules if tag in rule.tags]
        tag_reach[tag] = len(applicable)
        tag_burden[tag] = sum(len(rule.required_evidence) for rule in applicable)
    return {
        "rule-count": len(rules),
        "rule-family-count": len(RuleKind),
        "tag-vocabulary-size": len(RULE_TAG_VOCABULARY),
        "structural-invariant-count": len(all_invariants(rules)),
        "registry-digest-hex-length": len(registry_digest(rules)),
        "figure-plate-count": len(FIGURE_PLATES),
    }


def test_every_declared_row_is_derived() -> None:
    rows = _rows()
    derived = _derived()
    assert rows, "ledger is empty; this gate would be vacuous"
    for claim_id, value in rows.items():
        assert claim_id in derived, f"row '{claim_id}' has no derivation"
        assert value == derived[claim_id], (
            f"row '{claim_id}' declares {value}, package derives {derived[claim_id]}"
        )


def test_every_derivation_has_a_row() -> None:
    rows = _rows()
    derived = _derived()
    for claim_id in derived:
        assert claim_id in rows, f"derivation '{claim_id}' has no ledger row"


def test_figure_plate_count_matches_live_builder() -> None:
    from violet_line.figures import FIGURE_PLATES

    rows = _rows()
    assert rows["figure-plate-count"] == len(FIGURE_PLATES)
