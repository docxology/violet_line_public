"""Prepared line_set binding schema and identity metadata."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BINDING = ROOT / "data" / "binding_declaration.json"

#: Every kwarg a maintainer's LineEntry constructor accepts.
LINE_ENTRY_FIELDS = frozenset(
    {
        "id",
        "color",
        "question",
        "job",
        "must_not_become",
        "opus_stage",
        "working_position",
        "package_name",
        "registry_noun",
        "verdict_noun",
    }
)


def _binding() -> dict:
    return json.loads(BINDING.read_text(encoding="utf-8"))


def test_binding_parses_and_matches_brief() -> None:
    binding = _binding()
    assert binding["id"] == "violet_line"
    assert binding["color"] == "violet"
    assert binding["package_name"] == "violet_line"


def test_binding_field_set_is_exactly_line_entry_kwargs() -> None:
    assert frozenset(_binding()) == LINE_ENTRY_FIELDS


def test_binding_is_stageless_and_unpositioned() -> None:
    binding = _binding()
    assert binding["opus_stage"] is None
    assert binding["working_position"] is None


def test_binding_declares_registry_and_verdict_nouns() -> None:
    binding = _binding()
    assert (
        isinstance(binding["registry_noun"], str) and binding["registry_noun"].strip()
    )
    assert isinstance(binding["verdict_noun"], str) and binding["verdict_noun"].strip()


def test_must_not_become_declared() -> None:
    binding = _binding()
    assert binding["must_not_become"].strip()
