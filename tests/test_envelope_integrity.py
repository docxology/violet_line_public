from dataclasses import replace
import json

import pytest

from violet_line import (
    AffectedProject,
    ENVELOPE_SCHEMA,
    SCOPE_AND_NONCLAIMS,
    __version__,
    assessment_digest,
    envelope_matches_assessment,
    ledger_envelope,
    review_project,
)


@pytest.mark.parametrize(
    "changes",
    [
        {"native_status": "ACCOUNTED"},
        {"schema_version": "future"},
        {"line_id": "other"},
    ],
)
def test_payload_metadata_tampering_breaks_binding(changes):
    result = review_project(
        AffectedProject("p", tags=frozenset({"research"})), as_of="2026-10-20"
    )
    envelope = ledger_envelope(result, __version__, "s")
    assert not envelope_matches_assessment(replace(envelope, **changes), result)


def test_builder_refuses_false_registry_version():
    result = review_project(
        AffectedProject("p", tags=frozenset({"research"})), as_of="2026-10-20"
    )
    with pytest.raises(ValueError):
        ledger_envelope(result, "wrong-version", "s")


@pytest.fixture
def assessment():
    return review_project(
        AffectedProject("p", tags=frozenset({"research"})), as_of="2026-10-20"
    )


@pytest.mark.parametrize(
    "refs",
    [
        "source:whole",
        b"source:whole",
        {"source:whole": "value"},
        {"source:whole"},
        None,
    ],
)
def test_factory_rejects_noncollection_provenance(assessment, refs):
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, "subject", refs)


@pytest.mark.parametrize(
    "subject",
    [None, 7, b"subject", ["subject"], {"subject": "value"}],
)
def test_factory_rejects_nontext_subject(assessment, subject):
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, subject)


@pytest.mark.parametrize(
    "surrogate", ["\ud800", "\udbff", "\udc00", "\udfff", "\ud800\udc00"]
)
def test_factory_rejects_surrogates_in_transport_metadata(assessment, surrogate):
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, f"subject:{surrogate}")
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, "subject", [f"source:{surrogate}"])


@pytest.mark.parametrize("reference", ["", " \t\n", None, 7, b"source", ["source"]])
def test_factory_rejects_blank_or_nontext_reference(assessment, reference):
    with pytest.raises(ValueError):
        ledger_envelope(assessment, __version__, "subject", ("source:valid", reference))


@pytest.mark.parametrize("container", [tuple, list])
def test_factory_preserves_reference_text_order_and_canonical_payload(
    assessment, container
):
    refs = (" source:z/é ", "source:a/e\u0301/\U0001f642", " source:z/é ")
    envelope = ledger_envelope(
        assessment, __version__, " subject:e\u0301/\U0001f642 ", container(refs)
    )
    expected = {
        "line_id": "violet_line",
        "native_status": assessment.status.value,
        "registry_digest": assessment.registry_digest,
        "registry_version": __version__,
        "report_ref": assessment_digest(assessment),
        "review_date": "2026-10-20",
        "schema_version": ENVELOPE_SCHEMA,
        "scope_and_nonclaims": list(SCOPE_AND_NONCLAIMS),
        "source_snapshot_refs": list(refs),
        "subject_id": " subject:e\u0301/\U0001f642 ",
    }
    assert isinstance(envelope.source_snapshot_refs, tuple)
    assert envelope.source_snapshot_refs == refs
    assert envelope.canonical() == expected
    encoded = json.dumps(envelope.canonical(), ensure_ascii=False).encode("utf-8")
    assert json.loads(encoded) == expected
    assert b"source:a/e\xcc\x81/\xf0\x9f\x99\x82" in encoded
    assert envelope_matches_assessment(envelope, assessment)


def test_frozen_envelope_detaches_input_and_canonical_reference_lists(assessment):
    refs = ["source:z", "source:a"]
    envelope = ledger_envelope(assessment, __version__, "subject", refs)
    original_payload = envelope.canonical()
    refs[0] = "source:replacement"
    refs.append("source:extra")
    exported_payload = envelope.canonical()
    exported_payload["source_snapshot_refs"].append("source:export-only")
    assert envelope.source_snapshot_refs == ("source:z", "source:a")
    assert envelope.canonical() == original_payload
    assert envelope_matches_assessment(envelope, assessment)


@pytest.mark.parametrize("subject", ["", " \t", "é/e\u0301/\U0001f642", "s" * 4097])
def test_scalar_subject_contract_remains_blank_allowed_and_unbounded(
    assessment, subject
):
    reference = " source:" + "r" * 4097 + "/\U0001f642 "
    envelope = ledger_envelope(assessment, __version__, subject, [reference])
    assert envelope.subject_id == subject
    assert envelope.canonical()["subject_id"] == subject
    assert envelope.source_snapshot_refs == (reference,)
