"""Coverage of a declared manifest; never discovery of all affected people."""

from __future__ import annotations

from .intake import MAX_RECORDS, text
from .records import ConsentRecord, CoverageFinding, CoverageManifest, CoverageParty


def coverage_findings(manifest: CoverageManifest | None, history: tuple[ConsentRecord, ...]) -> tuple[CoverageFinding, ...]:
    if manifest is None:
        return (CoverageFinding("COVERAGE_UNDECLARED", "", "no manifest; real-world coverage unknown"),)
    if (
        not isinstance(manifest, CoverageManifest) or not text(manifest.boundary)
        or not isinstance(manifest.limitations, tuple) or not manifest.limitations
        or not all(text(v) for v in manifest.limitations)
        or not isinstance(manifest.parties, tuple) or not manifest.parties
        or len(manifest.parties) > MAX_RECORDS
        or not isinstance(manifest.previous_digest, str)
        or not isinstance(manifest.change_note, str)
        or (manifest.change_note != "" and not text(manifest.change_note))
        or (
            manifest.previous_digest != ""
            and (not text(manifest.previous_digest) or not text(manifest.change_note))
        )
    ):
        return (CoverageFinding("MALFORMED_MANIFEST", "", "boundary, limitations and nonempty roster required"),)
    findings: list[CoverageFinding] = []
    expected: list[str] = []
    seen_entries: set[str] = set()
    duplicate_identifier = False
    for entry in manifest.parties:
        if (
            not isinstance(entry, CoverageParty) or not text(entry.party)
            or not text(entry.identification_source)
            or entry.unit not in ("individual", "enumerated-cohort", "representative-assertion")
            or not isinstance(entry.members, tuple) or len(entry.members) > MAX_RECORDS
            or not all(text(member) for member in entry.members)
        ):
            findings.append(CoverageFinding("MALFORMED_MANIFEST", "", "unusable party declaration"))
            continue
        if entry.unit == "enumerated-cohort":
            expected.extend(entry.members)
            if not entry.members:
                findings.append(CoverageFinding("UNENUMERATED_COHORT", entry.party, "cohort does not establish member coverage"))
        else:
            expected.append(entry.party)
        if entry.unit == "representative-assertion":
            findings.append(CoverageFinding("REPRESENTATION_UNRESOLVED", entry.party, "group assertion does not establish each member's statement"))
    if len(set(expected)) != len(expected):
        duplicate_identifier = True
    if duplicate_identifier:
        findings.append(CoverageFinding("DUPLICATE_MANIFEST_PARTY", "", "coverage identifiers must be distinct"))
    recorded = {r.party.strip() for r in history}
    for party in sorted(set(expected) - recorded):
        findings.append(CoverageFinding("MISSING_PARTY_RECORD", party, "no kept statement; no state inferred"))
    return tuple(sorted(findings, key=lambda f: (f.code, f.party, f.detail)))
