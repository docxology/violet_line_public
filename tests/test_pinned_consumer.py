import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from dataclasses import replace

from violet_line import (
    AffectedProject,
    CONSENT_RULES,
    __version__,
    ledger_envelope,
    review_project,
)

ROOT = Path(__file__).parent / "fixtures/pinned_consumer"
SOURCE = ROOT / "src/witness_register/envelopes.py"
SPEC = importlib.util.spec_from_file_location("violet_pinned_envelopes", SOURCE)
CONSUMER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CONSUMER
SPEC.loader.exec_module(CONSUMER)


def test_pinned_source_custody():
    provenance = json.loads((ROOT / "PROVENANCE.json").read_text())
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == provenance["sha256"]


def test_V22_unaccounted_and_out_of_scope_are_transport_successes():
    p = AffectedProject("p", tags=frozenset({"research"}))
    for rules, expected in (
        (CONSENT_RULES, "UNACCOUNTED"),
        ((replace(CONSENT_RULES[0], tags=frozenset({"writing"})),), "OUT_OF_SCOPE"),
    ):
        assessment = review_project(p, rules, as_of="2026-10-20")
        envelope = ledger_envelope(assessment, __version__, "synthetic-subject")
        accepted, issues = CONSUMER.intake_envelope(envelope.canonical())
        assert not issues and accepted.native_status == expected
        assert accepted.report_ref == envelope.report_ref


def test_V23_unknown_schema_is_refused_by_actual_consumer():
    a = review_project(
        AffectedProject("p", tags=frozenset({"research"})), as_of="2026-10-20"
    )
    envelope = ledger_envelope(a, __version__, "s").canonical()
    accepted, issues = CONSUMER.intake_envelope(
        {**envelope, "schema_version": "line.report-envelope/future"}
    )
    assert accepted is None
    assert any(i.code.value == "WRONG_SCHEMA" for i in issues)
    accepted, issues = CONSUMER.intake_envelope({**envelope, "report_ref": "altered"})
    assert accepted is None and issues
