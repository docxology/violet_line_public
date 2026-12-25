from dataclasses import replace
from importlib.resources import files
import json
from pathlib import Path
import os
import subprocess
import sys

import pytest

from violet_line import (
    AffectedProject,
    CONSENT_RULES,
    ConsentRecord,
    ConsentRule,
    CoverageManifest,
    CoverageParty,
    Documentation,
    EvidenceReference,
    LedgerStatus,
    RuleKind,
    canonical_assessment,
    assessment_digest,
    public_scope_export,
    RestrictedEvidence,
    review_project,
    review_json,
    review_file,
    UseDeclaration,
)
from violet_line.identity import digest

D = "2026-10-20"
R1 = (
    ConsentRule(
        "R1",
        "Recording only",
        "Record each declared party",
        frozenset({"research"}),
        ("statement",),
        RuleKind.RECORDING,
    ),
)
R0 = (replace(R1[0], tags=frozenset({"data"})),)
CASES = json.loads((Path(__file__).parent / "fixtures/review_cases.json").read_text())


def manifest(*parties):
    return CoverageManifest(
        tuple(CoverageParty(p, "synthetic roster") for p in parties),
        "synthetic project",
        ("declared set only; unknown populations remain unknown",),
    )


def project(records=(), parties=("A",), **kwargs):
    return AffectedProject(
        "synthetic",
        tuple(records),
        frozenset({"research"}),
        manifest(*parties),
        **kwargs,
    )


def statement(state="CONSENTED", **kwargs):
    values = dict(
        party="A",
        state=state,
        scope="internal named quotation",
        recorded_on="2026-10-01",
        statement_id="s1",
        material_id="sha256:material-a",
        descriptors=(("audience", "internal"),),
        provenance=EvidenceReference(
            "restricted:source", "recorder", "2026-10-01", "self-statement", "verified"
        ),
    )
    values.update(kwargs)
    return ConsentRecord(**values)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_V01_to_V10(case):
    p = project((ConsentRecord(**r) for r in case["records"]), tuple(case["parties"]))
    rules = {"R1": R1, "R0": R0, "invalid": ()}[case.get("registry", "R1")]
    result = review_project(p, rules, as_of=D)
    assert result.status.value == case["expected"]
    assert len(result.intake_dispositions) == len(p.records)
    if "intake" in case:
        assert result.intake_dispositions[0].code.value == case["intake"]
    if "missing" in case:
        assert any(
            f.code == "MISSING_PARTY_RECORD" and f.party == case["missing"]
            for f in result.coverage_findings
        )
    assert not any(
        "permission_granted" in key for key in json.loads(canonical_assessment(result))
    )


def test_V11_history_retains_withdrawal_at_boundary():
    prior = statement()
    later = statement("WITHDRAWN", statement_id="s2", recorded_on=D, supersedes=("s1",))
    p = project((prior, later))
    before = review_project(p, R1, as_of="2026-10-19")
    after = review_project(p, R1, as_of=D)
    assert tuple(r.state for r in before.history) == ("CONSENTED",)
    assert {r.state for r in after.history} == {"CONSENTED", "WITHDRAWN"}
    assert later in p.records


def test_V12_permutation_changes_input_identity_only():
    records = (statement(), statement("WITHDRAWN", statement_id="s2", recorded_on=D))
    a = review_project(project(records), R1, as_of=D)
    b = review_project(project(reversed(records)), R1, as_of=D)
    assert a.findings == b.findings
    assert a.coverage_findings == b.coverage_findings
    assert a.history == b.history
    assert (
        dict(a.identity)["raw_submission_digest"]
        != dict(b.identity)["raw_submission_digest"]
    )


def test_V13_same_time_conflict_is_unresolved():
    rules = (replace(R1[0], conflict_sensitive=True),)
    a = review_project(project((statement(),)), rules, as_of=D)
    b = review_project(
        project((statement(), statement("DECLINED", statement_id="s2"))), rules, as_of=D
    )
    assert a.status is LedgerStatus.ACCOUNTED
    assert b.status is LedgerStatus.UNACCOUNTED
    assert any(f.code == "UNRESOLVED_CONFLICT" for f in b.coverage_findings)


def test_V14_scope_widening_requires_fresh_documentation():
    record = statement()
    use = UseDeclaration(
        "A", "s1", record.material_id, record.scope, record.descriptors
    )
    rules = (replace(R1[0], obligation="scope"),)
    good = review_project(project((record,), uses=(use,)), rules, as_of=D)
    bad = review_project(
        project((record,), uses=(replace(use, scope="publication"),)), rules, as_of=D
    )
    assert good.status is LedgerStatus.ACCOUNTED
    assert bad.status is LedgerStatus.UNACCOUNTED


def test_worked_review_matrix():
    source = files("violet_line").joinpath("affected-parties.json").read_bytes()
    assert review_json(source, as_of=D).status is LedgerStatus.ACCOUNTED

    def check(submission, code):
        result = review_json(json.dumps(submission).encode("utf-8"), as_of=D)
        assert result.status is LedgerStatus.UNACCOUNTED
        assert any(code in finding.unmet_obligations for finding in result.findings)
        return result

    missing = json.loads(source)
    missing["records"].pop()
    missing_result = check(missing, "MISSING_PARTY_RECORD:B")
    assert tuple(record.party for record in missing_result.history) == ("A",)

    widened = json.loads(source)
    widened["uses"][0]["scope"] = "external quotation"
    check(widened, "FRESH_SCOPE_DOCUMENTATION_REQUIRED:A")

    withdrawn = json.loads(source)
    statement = {
        key: value
        for key, value in withdrawn["records"][0].items()
        if key != "provenance"
    }
    statement.update(
        state="WITHDRAWN", recorded_on=D, statement_id="A-2", supersedes=["A-1"]
    )
    withdrawn["records"].append(statement)
    before = review_json(json.dumps(withdrawn).encode("utf-8"), as_of="2026-10-19")
    assert before.status is LedgerStatus.ACCOUNTED
    assert before.intake_dispositions[-1].code.value == "SET_ASIDE_FUTURE_DATE"
    after = check(withdrawn, "REFUSAL_OR_WITHDRAWAL_REQUIRES_REVIEW:A")
    assert {record.state for record in after.history if record.party == "A"} == {
        "CONSENTED",
        "WITHDRAWN",
    }
    scope = next(
        finding for finding in after.findings if finding.rule_id == "scope-matched"
    )
    assert "SUPERSEDED_SCOPE_DOCUMENTATION:A" in scope.unmet_obligations

    declined = json.loads(source)
    declined["records"][0]["state"] = "DECLINED"
    check(declined, "REFUSAL_OR_WITHDRAWAL_REQUIRES_REVIEW:A")


@pytest.mark.parametrize("obligation", ["scope", "downstream"])
@pytest.mark.parametrize(
    "day,retired",
    [
        ("2026-10-09", False),
        ("2026-10-10", True),
        ("2026-10-11", True),
    ],
)
def test_explicit_positive_replacement_retires_current_use(obligation, day, retired):
    old = statement(descriptors=(("audience", "publication"),))
    replacement = statement(
        statement_id="s2",
        recorded_on="2026-10-02",
        effective_on="2026-10-10",
        supersedes=("s1",),
    )
    use = UseDeclaration(
        "A", "s1", old.material_id, old.scope, old.descriptors, "recipient", "notice:s1"
    )
    rules = (replace(R1[0], obligation=obligation),)
    result = review_project(project((old, replacement), uses=(use,)), rules, as_of=day)
    assert result.status is (
        LedgerStatus.UNACCOUNTED if retired else LedgerStatus.ACCOUNTED
    )
    assert {r.statement_id for r in result.history} == (
        {"s1", "s2"} if retired else {"s1"}
    )
    gaps = {gap for finding in result.findings for gap in finding.unmet_obligations}
    assert ("SUPERSEDED_SCOPE_DOCUMENTATION:A" in gaps) is retired


@pytest.mark.parametrize("obligation", ["scope", "downstream"])
@pytest.mark.parametrize("day", ["2026-10-10", "2026-10-11"])
def test_positive_replacement_supports_its_own_current_use(obligation, day):
    old = statement(descriptors=(("audience", "publication"),))
    replacement = statement(
        statement_id="s2",
        recorded_on="2026-10-02",
        effective_on="2026-10-10",
        supersedes=("s1",),
    )
    use = UseDeclaration(
        "A",
        "s2",
        replacement.material_id,
        replacement.scope,
        replacement.descriptors,
        "recipient",
        "notice:s2",
    )
    result = review_project(
        project((old, replacement), uses=(use,)),
        (replace(R1[0], obligation=obligation),),
        as_of=day,
    )
    assert result.status is LedgerStatus.ACCOUNTED
    assert {r.statement_id for r in result.history} == {"s1", "s2"}


def test_newer_positive_without_explicit_replacement_does_not_retire_use():
    old = statement(descriptors=(("audience", "publication"),))
    newer = statement(statement_id="s2", recorded_on="2026-10-02")
    use = UseDeclaration("A", "s1", old.material_id, old.scope, old.descriptors)
    result = review_project(
        project((old, newer), uses=(use,)),
        (replace(R1[0], obligation="scope"),),
        as_of=D,
    )
    assert result.status is LedgerStatus.ACCOUNTED
    assert {r.statement_id for r in result.history} == {"s1", "s2"}


@pytest.mark.parametrize(
    "change",
    [
        {"party": "B"},
        {"material_id": "sha256:other"},
        {"scope": "publication"},
        {"effective_on": "2026-10-01"},
        {"recorded_on": None},
        {"supersedes": ("missing",)},
    ],
)
def test_invalid_positive_supersession_does_not_claim_retirement(change):
    old = statement()
    replacement = statement(
        statement_id="s2", recorded_on="2026-10-02", supersedes=("s1",)
    )
    replacement = replace(replacement, **change)
    use = UseDeclaration("A", "s1", old.material_id, old.scope, old.descriptors)
    result = review_project(
        project((old, replacement), uses=(use,)),
        (replace(R1[0], obligation="scope"),),
        as_of=D,
    )
    assert result.status is LedgerStatus.UNACCOUNTED
    assert {r.statement_id for r in result.history} == {"s1", "s2"}
    gaps = {gap for finding in result.findings for gap in finding.unmet_obligations}
    assert any(gap.startswith("UNRESOLVED_SUPERSESSION:") for gap in gaps)
    assert "SUPERSEDED_SCOPE_DOCUMENTATION:A" not in gaps


def test_V15_duplicates_do_not_increase_coverage():
    a = review_project(project((statement(),)), R1, as_of=D)
    b = review_project(project((statement(),) * 100), R1, as_of=D)
    assert a.history == b.history
    assert a.findings == b.findings
    assert len(b.intake_dispositions) == 100


def test_V16_unrelated_parties_do_not_compensate():
    records = (statement(),) + tuple(
        statement(party=f"unrelated-{i}", statement_id=f"u-{i}") for i in range(100)
    )
    result = review_project(project(records, ("A", "B")), R1, as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert any(
        f.code == "MISSING_PARTY_RECORD" and f.party == "B"
        for f in result.coverage_findings
    )


def test_V17_mixed_dispositions_keep_missing_party_visible():
    result = review_project(
        project((statement(), ConsentRecord("B", "maybe")), ("A", "B")), R1, as_of=D
    )
    assert len(result.intake_dispositions) == 2
    assert len(result.history) == 1
    assert any(
        f.code == "MISSING_PARTY_RECORD" and f.party == "B"
        for f in result.coverage_findings
    )


def test_V18_no_rule_preserves_bad_intake_diagnostic():
    result = review_project(project((ConsentRecord("A", "maybe"),)), R0, as_of=D)
    assert result.status is LedgerStatus.OUT_OF_SCOPE
    assert result.intake_dispositions[0].code.value == "SET_ASIDE_UNKNOWN_STATE"


def test_V19_registry_content_changes_identity():
    p = project((statement(),))
    a = review_project(p, R1, as_of=D)
    b = review_project(p, (replace(R1[0], wire="changed judgment"),), as_of=D)
    assert a.registry_digest != b.registry_digest
    assert dict(a.identity)["registry_version"] == dict(b.identity)["registry_version"]
    assert assessment_digest(a) != assessment_digest(b)


def test_V20_hash_seed_and_locale_stability():
    code = "from violet_line import *; print(canonical_assessment(review_project(AffectedProject('p',(ConsentRecord('A','DECLINED'),),frozenset({'research','data'})),as_of='2026-10-20')))"
    outputs = [
        subprocess.run(
            [sys.executable, "-c", code],
            env={**os.environ, "PYTHONHASHSEED": seed, "LC_ALL": locale},
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        for seed, locale in (("0", "C"), ("1", "en_US.UTF-8"), ("42", "C"))
    ]
    assert len(set(outputs)) == 1


def test_V21_public_export_and_restricted_resolution():
    private = RestrictedEvidence(
        "restricted:source",
        "private@example.invalid refusal explanation",
        frozenset({"reviewer"}),
        "2027-01-01",
    )
    result = review_project(project((statement(),)), R1, as_of=D)
    exported = public_scope_export(result, ("s1",))
    body = json.dumps(exported)
    assert "internal named quotation" in body
    assert private.body not in body and private.reference not in body
    assert "recorder" not in body and '"party"' not in body
    assert private.resolve("reviewer") == private.body
    with pytest.raises(PermissionError):
        private.resolve("recipient")
    assert replace(private, tombstone=True).resolve("reviewer") == "TOMBSTONE"


def test_V24_missing_manifest_is_an_explicit_limit():
    p = replace(project((statement(),)), coverage=None)
    result = review_project(p, R1, as_of=D)
    assert any(f.code == "COVERAGE_UNDECLARED" for f in result.coverage_findings)


@pytest.mark.parametrize("state", ["CONSENTED", "DECLINED", "WITHDRAWN"])
@pytest.mark.parametrize("recorded_on", ["2026-10-01", None])
def test_named_recording_rule_does_not_require_consent(state, recorded_on):
    result = review_project(
        project((statement(state, recorded_on=recorded_on),)), R1, as_of=D
    )
    assert result.status is LedgerStatus.ACCOUNTED
    assert result.history[0].state == state


@pytest.mark.parametrize(
    "change",
    [
        {"scope": "anonymized quotation"},
        {"descriptors": (("audience", "publication"),)},
        {"descriptors": (("channel", "onward sharing"),)},
        {"statement_id": "missing"},
    ],
)
def test_scope_boundaries_are_not_inferred(change):
    record = statement()
    use = UseDeclaration(
        "A", "s1", record.material_id, record.scope, record.descriptors
    )
    result = review_project(
        project((record,), uses=(replace(use, **change),)),
        (replace(R1[0], obligation="scope"),),
        as_of=D,
    )
    assert result.status is LedgerStatus.UNACCOUNTED


def test_downstream_requires_notice_and_withdrawal_is_not_erased():
    record = statement()
    use = UseDeclaration(
        "A",
        "s1",
        record.material_id,
        record.scope,
        record.descriptors,
        "recipient",
        "notice:s1",
    )
    rules = (replace(R1[0], obligation="downstream"),)
    assert (
        review_project(project((record,), uses=(use,)), rules, as_of=D).status
        is LedgerStatus.ACCOUNTED
    )
    assert (
        review_project(
            project((record,), uses=(replace(use, scope_reference=""),)), rules, as_of=D
        ).status
        is LedgerStatus.UNACCOUNTED
    )
    withdrawn = statement("WITHDRAWN", statement_id="s2", recorded_on=D)
    assert (
        review_project(project((record, withdrawn), uses=(use,)), rules, as_of=D).status
        is LedgerStatus.UNACCOUNTED
    )


@pytest.mark.parametrize(
    "recorded_on,effective_on",
    [
        ("2026-10-01", None),
        ("2026-10-01", "2026-10-02"),
        (None, None),
        (None, "2026-10-02"),
    ],
)
@pytest.mark.parametrize(
    "docs,available",
    [
        ((), False),
        ((Documentation("A", "removal_note", "restricted:removal"),), True),
        ((Documentation("A", "removal_note", "restricted:removal", False),), False),
        ((Documentation("B", "removal_note", "restricted:removal"),), False),
        ((Documentation("A", "intermediary_note", "restricted:removal"),), False),
    ],
)
def test_withdrawal_requires_declared_date_and_available_note(
    recorded_on, effective_on, docs, available
):
    record = statement("WITHDRAWN", recorded_on=recorded_on, effective_on=effective_on)
    rules = tuple(rule for rule in CONSENT_RULES if rule.id == "withdrawal-honored")
    p = replace(project((record,), documentation=docs), tags=frozenset({"data"}))
    result = review_project(p, rules, as_of=D)
    expected = (
        LedgerStatus.ACCOUNTED
        if recorded_on and available
        else LedgerStatus.UNACCOUNTED
    )
    assert result.status is expected
    assert result.history == (record,)
    gaps = set(result.findings[0].unmet_obligations)
    assert ("WITHDRAWAL_DATE_MISSING:A" in gaps) is (recorded_on is None)
    assert ("DOCUMENTATION_MISSING:A:removal_note" in gaps) is (not available)
    assert any(f.code == "UNDATED_STATEMENT" for f in result.coverage_findings) is (
        recorded_on is None
    )


def test_provenance_stays_unverified_and_can_be_required():
    record = statement(provenance=EvidenceReference("restricted:x", "recorder", D))
    result = review_project(project((record,)), R1, as_of=D)
    assert any(f.code == "UNVERIFIED_EVIDENCE" for f in result.coverage_findings)
    result = review_project(
        project((record,)), (replace(R1[0], require_provenance=True),), as_of=D
    )
    assert result.status is LedgerStatus.UNACCOUNTED


def test_cohort_representation_and_manifest_changes_are_visible():
    p = project((statement(),))
    for unit, code in (
        ("representative-assertion", "REPRESENTATION_UNRESOLVED"),
        ("enumerated-cohort", "UNENUMERATED_COHORT"),
    ):
        m = replace(p.coverage, parties=(CoverageParty("group", "roster", unit),))
        result = review_project(replace(p, coverage=m), R1, as_of=D)
        assert any(f.code == code for f in result.coverage_findings)
    changed = replace(
        p.coverage,
        previous_digest=digest(p.coverage),
        change_note="removed B from declared project boundary",
    )
    assert digest(changed) != digest(p.coverage)


def test_whole_file_failures_and_migration(tmp_path):
    for payload in (
        b"{",
        b"\xff",
        b"[]",
        b'{"schema_version":"future"}',
        b"[" * 30 + b"0" + b"]" * 30,
        b" " * 1_048_577,
    ):
        result = review_json(payload, as_of=D)
        assert result.status is LedgerStatus.UNACCOUNTED
        assert result.report_notes and not result.intake_dispositions
    payload = json.dumps(
        {
            "description": "p",
            "tags": ["research"],
            "records": [{"party": "A", "state": "DECLINED"}],
        }
    ).encode()
    path = tmp_path / "input.json"
    path.write_bytes(payload)
    result = review_file(path, as_of=D)
    assert result.history[0].state == "DECLINED"
    assert "source_file_digest" in dict(result.identity)
    assert review_file(tmp_path / "missing", as_of=D).report_notes == (
        "FILE_UNAVAILABLE",
    )


@pytest.mark.parametrize(
    "members",
    [
        '"description":"first","description":"replacement"',
        '"records":[{"party":"A","state":"DECLINED","state":"CONSENTED"}]',
        '"records":[{"party":"A","state":"CONSENTED","provenance":'
        '{"reference":"synthetic:source","recorder":"synthetic","captured_on":"2026-10-01",'
        '"available":false,"available":true}}]',
        '"records":[],"reco\\u0072ds":[{"party":"A","state":"CONSENTED"}]',
    ],
)
def test_duplicate_json_members_cannot_replace_evidence(members):
    payload = ('{"tags":["research"],' + members + "}").encode()
    result = review_json(payload, as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.report_notes[0].startswith("DECODE_FAILURE")
    assert not result.history and not result.intake_dispositions


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
def test_non_json_numeric_constants_fail_the_whole_submission(constant):
    payload = (
        '{"description":"synthetic","tags":["research"],"records":['
        '{"party":"A","state":"DECLINED"},' + constant + "]}"
    ).encode()
    result = review_json(payload, as_of=D)
    assert result.status is LedgerStatus.UNACCOUNTED
    assert result.report_notes[0].startswith("DECODE_FAILURE")
    assert not result.history and not result.intake_dispositions


def test_json_native_replay_retains_distinct_statements_and_source_identity():
    payload = json.dumps(
        {
            "description": "synthetic",
            "tags": ["research"],
            "records": [
                {
                    "party": "A",
                    "state": "DECLINED",
                    "statement_id": "s1",
                    "recorded_on": "2026-10-01",
                },
                {
                    "party": "A",
                    "state": "CONSENTED",
                    "statement_id": "s2",
                    "recorded_on": "2026-10-02",
                    "supersedes": ["s1"],
                },
            ],
        }
    ).encode()
    first = review_json(payload, as_of=D)
    replay = review_json(payload, as_of=D)
    assert canonical_assessment(first) == canonical_assessment(replay)
    assert assessment_digest(first) == assessment_digest(replay)
    assert {(r.statement_id, r.state) for r in first.history} == {
        ("s1", "DECLINED"),
        ("s2", "CONSENTED"),
    }
    native = json.loads(canonical_assessment(first))
    assert native["schema_version"] == "violet.assessment/3.0"
    assert native["identity"]["evaluator_version"] == "violet.evaluator/3.0"
    import hashlib

    assert (
        native["identity"]["source_file_digest"] == hashlib.sha256(payload).hexdigest()
    )


def test_public_export_requires_referenced_scope():
    result = review_project(project((statement(),)), R1, as_of=D)
    for ids in ((), ("absent",)):
        with pytest.raises(ValueError):
            public_scope_export(result, ids)
