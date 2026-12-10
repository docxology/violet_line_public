"""Derivation of ``data/formalism_claim_ledger.json`` from the manuscript and package.

The external publication engine's evidence registry knows ``fig:``/``sec:``/
``tbl:``/``eq:``/``lst:`` label prefixes and treats every other ``[@x]`` as a
bibliography key, so a formalism reference is reported as an unsupported
citation unless the project declares it. This module parses the manuscript's
``::: {#...}`` block labels and rewrites the ledger's citation rows; numeric
rows are re-derived live in ``tests/test_formalism_claim_ledger.py`` and are
never hardcoded here.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANUSCRIPT = ROOT / "docs" / "manuscript"
FORMALISM = MANUSCRIPT / "03b_formalism.md"
LEDGER = ROOT / "data" / "formalism_claim_ledger.json"

_BLOCK = re.compile(r"^::: \{\.(?P<kind>[a-z]+)(?P<attrs>[^}]*)\}\s*$", re.M)
_LABEL = re.compile(r"#((?:def|prop|thm|lem|cor|rem|ax|clm|ex):[a-z0-9-]+)")


def declared_labels() -> list[str]:
    """Every formalism-block label declared in the formalism file, sorted."""

    text = FORMALISM.read_text(encoding="utf-8")
    labels: set[str] = set()
    for match in _BLOCK.finditer(text):
        label = _LABEL.search(match.group("attrs"))
        if label:
            labels.add(label.group(1))
    return sorted(labels)


def build_ledger() -> str:
    """Rewrite the ledger's citation rows and return the summary line."""

    labels = declared_labels()
    if not labels:
        raise SystemExit(
            "gen_formalism_ledger.py: no formalism block labels found in "
            f"{FORMALISM.relative_to(ROOT)}; refusing to write an empty ledger"
        )
    ledger = {
        "schema": "violet-formalism-claim-ledger-v1",
        "claims": [
            {
                "claim_id": f"formalism-{label}",
                "kind": "citation",
                "value": label,
                "source": "scripts/gen_formalism_ledger.py",
                "artifact_path": "docs/manuscript/03b_formalism.md",
                "source_tier": "derived",
            }
            for label in labels
        ],
    }
    LEDGER.write_text(
        json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return f"wrote {len(labels)} citation rows to {LEDGER.relative_to(ROOT)}"
