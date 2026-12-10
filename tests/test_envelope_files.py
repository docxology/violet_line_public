"""Validate prepared witness-register envelopes against the frozen schema."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

#: Frozen field structure of line.report-envelope/1.0, taken from the
#: witness register's stored envelopes.
FROZEN_FIELDS = frozenset(
    {
        "line_id",
        "native_status",
        "registry_digest",
        "registry_version",
        "report_ref",
        "review_date",
        "schema_version",
        "scope_and_nonclaims",
        "source_snapshot_refs",
        "subject_id",
    }
)


def test_worked_envelope_matches_schema() -> None:
    path = ROOT / "data" / "envelopes" / "violet_line_worked.json"
    envelope = json.loads(path.read_text(encoding="utf-8"))
    assert frozenset(envelope) == FROZEN_FIELDS
    assert envelope["line_id"] == "violet_line"
    assert envelope["schema_version"] == "line.report-envelope/1.0"
    assert envelope["native_status"] in {"ACCOUNTED", "UNACCOUNTED", "OUT_OF_SCOPE"}
    assert len(envelope["registry_digest"]) == 64
    assert len(envelope["report_ref"]) == 64


def test_same_subject_envelope_matches_schema() -> None:
    path = ROOT / "data" / "envelopes" / "violet_line_same_subject.json"
    envelope = json.loads(path.read_text(encoding="utf-8"))
    assert frozenset(envelope) == FROZEN_FIELDS
    assert envelope["line_id"] == "violet_line"
    assert envelope["schema_version"] == "line.report-envelope/1.0"
