"""Staged intake: set-asides with notes, never crashes, never invented."""

from __future__ import annotations

from datetime import date

from violet_line import ConsentRecord, IntakeCode, run_intake

D = date(2026, 8, 29)


def test_kept_records_pass_through() -> None:
    kept, findings = run_intake(
        (ConsentRecord("a", "CONSENTED", recorded_on="2026-08-01"),), as_of=D
    )
    assert len(kept) == 1
    assert findings[0].code is IntakeCode.KEPT


def test_malformed_party_set_aside() -> None:
    kept, findings = run_intake((ConsentRecord("  ", "CONSENTED"),), as_of=D)
    assert kept == ()
    assert findings[0].code is IntakeCode.SET_ASIDE_MALFORMED


def test_unknown_state_set_aside() -> None:
    kept, findings = run_intake((ConsentRecord("a", "maybe"),), as_of=D)
    assert kept == ()
    assert findings[0].code is IntakeCode.SET_ASIDE_UNKNOWN_STATE


def test_unreadable_date_set_aside() -> None:
    kept, findings = run_intake(
        (ConsentRecord("a", "CONSENTED", recorded_on="not-a-date"),), as_of=D
    )
    assert kept == ()
    assert findings[0].code is IntakeCode.SET_ASIDE_UNREADABLE_DATE


def test_future_date_set_aside() -> None:
    kept, findings = run_intake(
        (ConsentRecord("a", "CONSENTED", recorded_on="2026-12-01"),), as_of=D
    )
    assert kept == ()
    assert findings[0].code is IntakeCode.SET_ASIDE_FUTURE_DATE


def test_undated_record_is_kept() -> None:
    kept, _ = run_intake((ConsentRecord("a", "DECLINED"),), as_of=D)
    assert len(kept) == 1


def test_empty_scan_is_empty_outcome_not_error() -> None:
    kept, findings = run_intake((), as_of=D)
    assert kept == ()
    assert findings == ()


def test_submission_order_preserved_not_sorted() -> None:
    records = (
        ConsentRecord("zeta", "CONSENTED"),
        ConsentRecord("alpha", "CONSENTED"),
        ConsentRecord("mid", "DECLINED"),
    )
    kept, _ = run_intake(records, as_of=D)
    assert [r.party for r in kept] == ["zeta", "alpha", "mid"]


def test_lowercase_state_accepted_case_insensitively() -> None:
    kept, _ = run_intake((ConsentRecord("a", "consented"),), as_of=D)
    assert len(kept) == 1
