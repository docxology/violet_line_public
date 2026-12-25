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
    ConsentState,
    IntakeCode,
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
    return {
        "rule-count": len(rules),
        "rule-family-count": len(RuleKind),
        "tag-vocabulary-size": len(RULE_TAG_VOCABULARY),
        "consent-state-count": len(ConsentState),
        "intake-disposition-count": len(IntakeCode),
        "research-applicable-rule-count": sum(
            1 for rule in rules if "research" in rule.tags
        ),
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
