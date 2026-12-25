from dataclasses import replace
import json

import pytest

from violet_line import (
    ConsentRecord,
    LedgerStatus,
    UseDeclaration,
    canonical_assessment,
    review_json,
    review_project,
)
from tests.test_review_contract import D, R1, project, statement


def test_review_identity_covers_all_tags_or_rejects_oversize():
    p = project((statement("DECLINED"),))
    a = review_project(
        replace(p, tags=tuple(["data"] * 1001 + ["research"])), R1, as_of=D
    )
    b = review_project(
        replace(p, tags=tuple(["data"] * 1001 + ["writing"])), R1, as_of=D
    )
    assert a.identity != b.identity
    assert a.status is LedgerStatus.UNACCOUNTED
    assert b.status is LedgerStatus.UNACCOUNTED


def test_scope_predicate_requires_valid_supersession_independently():
    old = statement("WITHDRAWN", statement_id="old", recorded_on="2026-10-01")
    new = statement(
        statement_id="new",
        recorded_on="2026-10-02",
        scope="publication",
        supersedes=("old",),
    )
    use = UseDeclaration("A", "new", new.material_id, new.scope, new.descriptors)
    result = review_project(
        project((old, new), uses=(use,)), (replace(R1[0], obligation="scope"),), as_of=D
    )
    assert result.status is LedgerStatus.UNACCOUNTED
    assert any(
        "UNRESOLVED_SUPERSESSION" in gap
        for f in result.findings
        for gap in f.unmet_obligations
    )


@pytest.mark.parametrize(
    "change",
    [
        {"uses": [[]]},
        {"coverage": {"parties": [[]], "boundary": "b", "limitations": ["l"]}},
    ],
)
def test_nested_nonobjects_are_structured_decode_failures(change):
    raw = {"description": "p", "tags": ["research"], **change}
    result = review_json(json.dumps(raw).encode(), as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.report_notes and not result.history


@pytest.mark.parametrize(
    "raw",
    [
        b'{"description":"\\ud800","tags":["research"]}',
        b'{"description":"p","tags":["research"],"records":[{"party":"A","state":"CONSENTED","scope":"\\ud800"}]}',
    ],
)
def test_lone_surrogates_produce_diagnostics_not_encoding_crashes(raw):
    result = review_json(raw, as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.report_notes
    canonical_assessment(result).encode("utf-8")


@pytest.mark.parametrize(
    "destination,reference", [(" ", "notice:x"), ("recipient", " "), (" ", " ")]
)
def test_downstream_whitespace_is_missing_documentation(destination, reference):
    r = statement()
    use = UseDeclaration(
        "A",
        r.statement_id,
        r.material_id,
        r.scope,
        r.descriptors,
        destination,
        reference,
    )
    result = review_project(
        replace(project((r,), uses=(use,)), tags=frozenset({"software"})), as_of=D
    )
    assert result.status is LedgerStatus.UNACCOUNTED


def test_rejected_records_do_not_echo_private_scope():
    result = review_project(
        project((ConsentRecord("A", "MAYBE", scope="UNIQUE-PRIVATE-SCOPE"),)),
        R1,
        as_of=D,
    )
    assert "UNIQUE-PRIVATE-SCOPE" not in canonical_assessment(result)


@pytest.mark.parametrize(
    "bad",
    [10**5000, ConsentRecord("B", "CONSENTED", scope=10**5000)],
    ids=["numeric-item", "numeric-annotation"],
)
def test_rejected_large_integer_preserves_mixed_input_dispositions(bad):
    result = review_project(project((statement("DECLINED"), bad)), R1, as_of=D)
    assert len(result.intake_dispositions) == 2
    assert [r.party for r in result.history] == ["A"]
    assert result.intake_dispositions[1].code.value == "SET_ASIDE_MALFORMED"
    canonical_assessment(result).encode("utf-8")
