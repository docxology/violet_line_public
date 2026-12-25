from violet_line import AffectedProject, ConsentRecord, LedgerStatus, review_project


def test_unknown_tags_do_not_prove_nonapplicability():
    project = AffectedProject("p", tags=frozenset({"typo"}))
    assert (
        review_project(project, as_of="2026-10-20").status is LedgerStatus.UNACCOUNTED
    )


def test_empty_registry_is_not_a_successful_scan():
    project = AffectedProject("p", tags=frozenset({"research"}))
    assert (
        review_project(project, (), as_of="2026-10-20").status
        is LedgerStatus.UNACCOUNTED
    )


def test_mixed_input_retains_valid_record_and_each_disposition():
    project = AffectedProject(
        "p", (ConsentRecord("A", "DECLINED"), None), frozenset({"research"})
    )
    result = review_project(project, as_of="2026-10-20")
    assert any("KEPT:" in note for note in result.intake_notes)
    assert any("SET_ASIDE_MALFORMED:" in note for note in result.intake_notes)


def test_later_row_cannot_hide_unrecorded_evidence():
    records = (ConsentRecord("A", "UNRECORDED"), ConsentRecord("A", "CONSENTED"))
    project = AffectedProject("p", records, frozenset({"research"}))
    assert (
        review_project(project, as_of="2026-10-20").status is LedgerStatus.UNACCOUNTED
    )


def test_shipped_scope_rule_requires_documentation():
    project = AffectedProject(
        "p", (ConsentRecord("A", "CONSENTED"),), frozenset({"software"})
    )
    result = review_project(project, as_of="2026-10-20")
    finding = next(f for f in result.findings if f.rule_id == "scope-matched")
    assert finding.status.value == "UNACCOUNTED"
