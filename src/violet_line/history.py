"""Retained statement history and unresolved conflicts; no row confers authority."""

from __future__ import annotations

from dataclasses import replace

from .identity import canonical, wire
from .records import ConsentRecord, CoverageFinding


def normalize(records: tuple[ConsentRecord, ...]) -> tuple[ConsentRecord, ...]:
    unique = {}
    for record in records:
        normalized = replace(
            record,
            party=record.party.strip(),
            state=record.state.strip().upper(),
            descriptors=tuple(sorted(record.descriptors)),
            supersedes=tuple(sorted(set(record.supersedes))),
        )
        unique[canonical(wire(normalized))] = normalized
    return tuple(unique[key] for key in sorted(unique))


def valid_supersession(prior: ConsentRecord, replacement: ConsentRecord) -> bool:
    """Check the declared boundary and strictly increasing effective day."""
    return (
        prior.party.strip() == replacement.party.strip()
        and prior.scope == replacement.scope
        and prior.material_id == replacement.material_id
        and prior.recorded_on is not None
        and replacement.recorded_on is not None
        and (prior.effective_on or prior.recorded_on)
        < (replacement.effective_on or replacement.recorded_on)
    )


def history_findings(history: tuple[ConsentRecord, ...]) -> tuple[CoverageFinding, ...]:
    findings: set[tuple[str, str, str]] = set()
    by_id: dict[str, list[ConsentRecord]] = {}
    for record in history:
        party = record.party.strip()
        if record.statement_id:
            by_id.setdefault(record.statement_id, []).append(record)
        if not record.recorded_on:
            findings.add(("UNDATED_STATEMENT", party, record.statement_id))
        if (
            record.provenance is None
            or record.provenance.verification != "verified"
            or record.provenance.authority == "unverified-third-party"
            or not record.provenance.available
        ):
            findings.add(("UNVERIFIED_EVIDENCE", party, record.statement_id))
    for statement_id, records in by_id.items():
        if len(records) > 1:
            for record in records:
                findings.add(
                    ("DUPLICATE_STATEMENT_ID", record.party.strip(), statement_id)
                )
    for record in history:
        party = record.party.strip()
        for ref in record.supersedes:
            candidates = by_id.get(ref)
            if (
                candidates is None
                or len(candidates) != 1
                or not valid_supersession(candidates[0], record)
            ):
                findings.add(("UNRESOLVED_SUPERSESSION", party, ref))
        for other in history:
            if (
                party == other.party.strip()
                and record.scope == other.scope
                and (
                    record.material_id == other.material_id
                    or record.material_id == ""
                    or other.material_id == ""
                )
                and record.state != other.state
                and (
                    (record.effective_on or record.recorded_on)
                    == (other.effective_on or other.recorded_on)
                    or not record.recorded_on
                    or not other.recorded_on
                )
            ):
                findings.add(
                    (
                        "UNRESOLVED_CONFLICT",
                        party,
                        "same boundary, conflicting or undated statements",
                    )
                )
    return tuple(CoverageFinding(*row) for row in sorted(findings))
