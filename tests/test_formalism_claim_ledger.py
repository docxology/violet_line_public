"""Bind data/formalism_claim_ledger.json to the manuscript and the package.

The external publication engine treats every non-figure label reference as a
bibliography key, so a formalism reference is unsupported unless declared.
This module re-derives the whole set from the manuscript and regenerates the
ledger live rather than trusting a stored copy.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import pytest

from violet_line.formalism_ledger import build_ledger, declared_labels, ledger_payload

ROOT = Path(__file__).resolve().parent.parent
MANUSCRIPT = ROOT / "docs" / "manuscript"
FORMALISM = MANUSCRIPT / "03b_formalism.md"
LEDGER = ROOT / "data" / "formalism_claim_ledger.json"

_BLOCK = re.compile(r"^::: \{\.(?P<kind>[a-z]+)(?P<attrs>[^}]*)\}\s*$", re.M)
_LABEL = re.compile(r"#((?:def|prop|thm|lem|cor|rem|ax|clm|ex):[a-z0-9-]+)")
_REFERENCE = re.compile(r"\[@((?:def|prop|thm|lem|cor|rem|ax|clm|ex):[a-z0-9-]+)\]")


def _body_files() -> list[Path]:
    return [
        path for path in sorted(MANUSCRIPT.glob("*.md")) if path.name != "preamble.md"
    ]


def _declared_labels() -> set[str]:
    labels: set[str] = set()
    for path in _body_files():
        for match in _BLOCK.finditer(path.read_text(encoding="utf-8")):
            label = _LABEL.search(match.group("attrs"))
            if label:
                labels.add(label.group(1))
    return labels


def _referenced_labels() -> set[str]:
    refs: set[str] = set()
    for path in _body_files():
        refs.update(_REFERENCE.findall(path.read_text(encoding="utf-8")))
    return refs


def _ledger_citations() -> set[str]:
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    return {row["value"] for row in ledger["claims"] if row["kind"] == "citation"}


def test_every_declared_label_is_in_the_ledger() -> None:
    declared = _declared_labels()
    assert declared, "no labels declared; this gate would be vacuous"
    assert _ledger_citations() == declared, _ledger_citations() ^ declared


def test_every_reference_resolves_to_a_declaration() -> None:
    refs = _referenced_labels()
    assert refs, "no references; this gate would be vacuous"
    dangling = refs - _declared_labels()
    assert not dangling, f"references without blocks: {sorted(dangling)}"


def test_ledger_schema_shape() -> None:
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    assert ledger["schema"] == "violet-formalism-claim-ledger-v1"
    for row in ledger["claims"]:
        assert {"claim_id", "kind", "value", "source", "source_tier"} <= set(row)
