"""Bounded decoded-record intake; dispositions never establish consent.

The domain is at most MAX_RECORDS inert values with bounded annotations.
Executable properties and resource exhaustion are outside this contract.
"""

from __future__ import annotations

import re
from datetime import date

from .enums import ConsentState, IntakeCode
from .records import ConsentRecord, EvidenceReference, IntakeFinding

MAX_RECORDS = 1000
MAX_TEXT = 4096
ACCEPTED_STATES = frozenset(state.value for state in ConsentState)
DESCRIPTOR_KEYS = frozenset({"purpose", "material", "audience", "channel", "duration", "attribution", "onward_sharing"})


def calendar_date(value: str) -> date:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("date must be YYYY-MM-DD without time or timezone")
    return date.fromisoformat(value)


def text(value: object) -> bool:
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_TEXT:
        return False
    try:
        value.encode("utf-8")
    except UnicodeError:
        return False
    return True


def descriptors_valid(value: object) -> bool:
    return (
        isinstance(value, tuple) and len(value) <= len(DESCRIPTOR_KEYS)
        and all(isinstance(pair, tuple) and len(pair) == 2 and isinstance(pair[0], str)
                and pair[0] in DESCRIPTOR_KEYS and text(pair[1]) for pair in value)
        and len({pair[0] for pair in value}) == len(value)
    )


def _disposition(record: object, review_date: date) -> tuple[IntakeCode, str]:
    if not isinstance(record, ConsentRecord) or not text(record.party) or not text(record.state):
        return IntakeCode.SET_ASIDE_MALFORMED, "record has no usable party or state"
    if record.state.strip().upper() not in ACCEPTED_STATES:
        return IntakeCode.SET_ASIDE_UNKNOWN_STATE, "state outside recorded vocabulary; set aside"
    if (
        (record.scope is not None and not text(record.scope))
        or not isinstance(record.statement_id, str) or (record.statement_id != "" and not text(record.statement_id))
        or not isinstance(record.material_id, str) or (record.material_id != "" and not text(record.material_id))
        or not isinstance(record.supersedes, tuple) or len(record.supersedes) > MAX_RECORDS
        or not all(text(item) for item in record.supersedes)
        or not descriptors_valid(record.descriptors)
    ):
        return IntakeCode.SET_ASIDE_MALFORMED, "malformed scope, identity, or annotations"
    dates = (record.recorded_on, record.effective_on)
    if record.provenance is not None:
        p = record.provenance
        if (
            not isinstance(p, EvidenceReference)
            or not all(text(v) for v in (p.reference, p.recorder, p.captured_on))
            or p.authority not in ("self-statement", "authorized-representative", "unverified-third-party")
            or p.verification not in ("verified", "unverified", "disputed")
            or type(p.available) is not bool
        ):
            return IntakeCode.SET_ASIDE_MALFORMED, "malformed provenance reference"
        dates += (p.captured_on,)
    for value in dates:
        if value is None:
            continue
        if not isinstance(value, str):
            return IntakeCode.SET_ASIDE_MALFORMED, "non-text date"
        try:
            parsed = calendar_date(value)
        except ValueError:
            return IntakeCode.SET_ASIDE_UNREADABLE_DATE, "unreadable date; set aside"
        if parsed > review_date:
            return IntakeCode.SET_ASIDE_FUTURE_DATE, "future evidence set aside"
    return IntakeCode.KEPT, "kept" if record.recorded_on else "kept without a date"


def run_intake(
    records: tuple[object, ...] | list[object], *, as_of: date,
) -> tuple[tuple[ConsentRecord, ...], tuple[IntakeFinding, ...]]:
    """Preserve order and one disposition per item inside the bounded domain.

    Invalid batches raise ValueError here; review_project reports that failure.
    """
    if not isinstance(records, (tuple, list)) or len(records) > MAX_RECORDS:
        raise ValueError("records must be a bounded tuple/list")
    kept: list[ConsentRecord] = []
    findings: list[IntakeFinding] = []
    for record in records:
        code, detail = _disposition(record, as_of)
        party = record.party if isinstance(record, ConsentRecord) and text(record.party) else ""
        findings.append(IntakeFinding(code, party, detail))
        if code is IntakeCode.KEPT and isinstance(record, ConsentRecord):
            kept.append(record)
    return tuple(kept), tuple(findings)
